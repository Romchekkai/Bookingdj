import random

import structlog
from rest_framework import filters, generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.hotels.helpers import generate_room_type_list, generate_rooms_list
from apps.hotels.models import HotelRoom, RoomType
from apps.hotels.serializers import HotelRoomSerializer, RoomTypesSerializer

logger = structlog.get_logger(__name__)

# Create your views here.

class RoomTypeListView(generics.ListAPIView):
    """Get room type list"""
    queryset = RoomType.objects.all()
    serializer_class = RoomTypesSerializer

class RoomTypesListGenerateView(APIView):
    """Auto generate room type list, bulk_create can result in the IntegrityError
     (service reload required)"""
    def post(self,request):
        room_types = generate_room_type_list()
        instances = [RoomType(**item) for item in room_types]
        try:
            created_types_of_room = RoomType.objects.bulk_create(instances)
        except Exception as e:
            logger.critical("room_types_creation_failed", error=str(e), exc_info=True)
            return Response(
                {"detail": "Внутренняя ошибка сервера"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
        return Response(
            RoomTypesSerializer(created_types_of_room, many=True).data,
            status=status.HTTP_201_CREATED
        )


class HotelRoomApiView(generics.ListAPIView):
    """Get hotels list with ordering by cost_per_night or created_at"""
    queryset = HotelRoom.objects.all()
    serializer_class = HotelRoomSerializer
    filter_backends = (filters.OrderingFilter,)
    ordering_fields = ['cost_per_night', 'created_at']

class HotelRoomDeleteView(generics.DestroyAPIView):
    """Delete hotel room"""
    queryset = HotelRoom.objects.all()
    serializer_class = HotelRoomSerializer

class HotelRoomGenerateView(APIView):
    """Auto generate room list"""
    def post(self, request):
        try:
            count = int(request.data.get("count", 5))
        except (TypeError, ValueError):
            return Response(
                {"detail": "count должен быть целым числом"}, status=status.HTTP_400_BAD_REQUEST
            )

        room_types = list(RoomType.objects.all())
        if not room_types:
            logger.warning(
                "no_room_types_found",
                method=request.method,
                path=request.path,
            )
            return Response(
                {"detail": "RoomType еще не создан."},
                status=status.HTTP_400_BAD_REQUEST
            )
        rooms_list = generate_rooms_list(room_types, count)
        instances = [HotelRoom(**item) for item in rooms_list]
        try:
            created_rooms = HotelRoom.objects.bulk_create(instances)
        except Exception as e:
            logger.critical("rooms_autogeneration_failed", error=str(e), exc_info=True)
            return Response(
                {"detail": "Внутренняя ошибка сервера"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        serializer = HotelRoomSerializer(created_rooms, many=True)
        return Response(
            {"rooms": serializer.data},
            status=status.HTTP_201_CREATED
        )

class HotelRoomCreateView(generics.CreateAPIView):
    queryset = HotelRoom.objects.all()
    serializer_class = HotelRoomSerializer

    def perform_create(self, serializer):
        instance = serializer.save()
        logger.info(
            "hotel_room_created",
            room_id=str(instance.id),
            number=instance.number,
            room_type_id=str(instance.room_type_id),
        )

