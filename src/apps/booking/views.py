from datetime import datetime

from rest_framework import filters, generics, status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.booking.models import Booking
from apps.booking.serializers import BookingSerializer
from apps.hotels.models import HotelRoom

# Create your views here.

class CreateBookingApiView(APIView):
    """Create a new booking"""
    def post(self, request):
        try:
            date_in = datetime.strptime(request.data.get('date_in'), "%Y-%m-%d").date()
            date_out = datetime.strptime(request.data.get('date_out'), "%Y-%m-%d").date()
        except (TypeError, ValueError) as e:
            return Response(
                {"detail": f"Некорректный формат даты: {e}"},
                status=status.HTTP_400_BAD_REQUEST
            )

        user_id = request.data.get('user_id')
        room_ids = request.data.get('room_ids')

        if not user_id or not room_ids:
            return Response(
                {"detail": "user_id и room_ids обязательны"},
                status=status.HTTP_400_BAD_REQUEST
            )

        existing_rooms = HotelRoom.objects.filter(id__in=room_ids)
        if existing_rooms.count() != len(room_ids):
            return Response(
                {"detail": "Один или несколько room_ids не существуют"},
                status=status.HTTP_400_BAD_REQUEST
            )

        reserved, reserved_rooms = is_reserved(room_ids, date_in, date_out)
        if reserved:
            return Response(
                {
                    "status": "reserved",
                    "reserved_rooms": list(reserved_rooms),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        total_days = (date_out - date_in).days
        total_cost = get_total_cost_booking(room_ids, total_days)

        created_booking = Booking.objects.create(
            user_id=user_id,
            date_in=date_in,
            date_out=date_out,
            total_cost=total_cost,
        )
        created_booking.rooms.add(*room_ids)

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
    """Get total cost of booking"""
    """Calculate total cost of booking"""
    rooms = HotelRoom.objects.filter(id__in=ids)
    return sum(room.cost_per_night * total_days for room in rooms)
