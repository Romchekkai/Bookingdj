from datetime import datetime

import structlog
from rest_framework import filters, generics, status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.booking.models import Booking
from apps.booking.serializers import BookingSerializer
from apps.hotels.models import HotelRoom

logger = structlog.get_logger(__name__)

# Create your views here.

class CreateBookingApiView(APIView):
    """Create a new booking"""

    def post(self, request):
        logger.debug("booking_create_request", data=request.data)
        try:
            date_in = datetime.strptime(request.data.get('date_in'), "%Y-%m-%d").date()
            date_out = datetime.strptime(request.data.get('date_out'), "%Y-%m-%d").date()
        except (TypeError, ValueError) as e:
            logger.warning("booking_invalid_date_format", error=str(e))
            return Response(
                {"detail": f"Некорректный формат даты: {e}"},
                status=status.HTTP_400_BAD_REQUEST
            )

        user_id = request.data.get('user_id')
        room_numbers = request.data.get('room_numbers')

        if not user_id or not room_numbers:
            logger.warning("booking_missing_required_fields", user_id=user_id, room_numbers=room_numbers)
            return Response(
                {"detail": "user_id и room_numbers обязательны"},
                status=status.HTTP_400_BAD_REQUEST
            )

        existing_rooms = HotelRoom.objects.filter(number__in=room_numbers)
        if existing_rooms.count() != len(set(room_numbers)):
            logger.warning("booking_invalid_room_numbers", room_numbers=room_numbers)
            return Response(
                {"detail": "Один или несколько room_numbers не существуют"},
                status=status.HTTP_400_BAD_REQUEST
            )

        room_ids = list(existing_rooms.values_list('id', flat=True))

        reserved, reserved_rooms = is_reserved(room_ids, date_in, date_out)
        if reserved:
            reserved_numbers = HotelRoom.objects.filter(id__in=reserved_rooms).values_list('number', flat=True)
            return Response(
                {
                    "status": "reserved",
                    "reserved_rooms": list(reserved_numbers),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        total_days = (date_out - date_in).days
        total_cost = get_total_cost_booking(room_ids, total_days)

        try:
            created_booking = Booking.objects.create(
                user_id=user_id,
                date_in=date_in,
                date_out=date_out,
                total_cost=total_cost,
            )
            created_booking.rooms.add(*room_ids)
        except Exception as e:
            logger.critical("booking_creation_failed", error=str(e), exc_info=True)
            return Response(
                {"detail": "Внутренняя ошибка сервера"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        logger.info("booking_created", booking_id=str(created_booking.id), total_cost=total_cost)
        return Response(BookingSerializer(created_booking).data, status=status.HTTP_201_CREATED)

class DeleteBookingApiView(generics.DestroyAPIView):
    """Delete a booking"""
    queryset = Booking.objects.all()
    serializer_class = BookingSerializer

    def perform_destroy(self, instance):
        if instance.status == 'completed':
            raise ValidationError("Нельзя удалить завершённую бронь")
        instance.delete()

class BookingListApiView(generics.ListAPIView):
    """List all bookings"""
    queryset = Booking.objects.all()
    serializer_class = BookingSerializer
    filter_backends = (filters.OrderingFilter,)
    ordering_fields = ('created_at',)
    ordering = ('created_at',)

class BookingListByRoomApiView(generics.ListAPIView):
    """List all bookings for a specific hotel room, sorted by date_in"""
    serializer_class = BookingSerializer

    def get_queryset(self):
        room_number = self.kwargs['room_number']
        return Booking.objects.filter(rooms__number=room_number).order_by('date_in')




# def is_reserved(ids:list[uuid.UUID], date_in, date_out) -> bool:
#     """Check if rooms is reserved or not"""
#     bookings_obj = list(Booking.objects.filter(rooms__id__in= ids).distinct())
#     for i in bookings_obj:
#         if date_in <= i.date_out and i.date_in <= date_out:
#             return True
#     return False

def is_reserved(ids: list, date_in, date_out) -> tuple[bool, set]:
    """Check if reserved room, returns ids for occupied rooms"""
    bookings_obj = Booking.objects.filter(rooms__id__in=ids, date_in__lt=date_out,
                                          date_out__gt=date_in).distinct()
    if not bookings_obj.exists():
        return False, set()

    reserved_room_ids = set()
    for booking in bookings_obj:
        booking_room_ids = set(str(room_id) for room_id
                               in booking.rooms.values_list('id', flat=True))
        reserved_room_ids |= booking_room_ids & set(str(i) for i in ids)

    return True, reserved_room_ids
def get_total_cost_booking(ids: list, total_days: int) -> int:
    """Calculate total cost of booking"""
    rooms = HotelRoom.objects.filter(id__in=ids)
    return sum(room.cost_per_night * total_days for room in rooms)
