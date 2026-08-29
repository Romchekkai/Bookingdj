import random

from rest_framework import filters, generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.hotels.helpers import generate_room_type_list, generate_rooms_list
from apps.hotels.models import HotelRoom, RoomType
from apps.hotels.serializers import HotelRoomSerializer, RoomTypesSerializer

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
        created_types_of_room = RoomType.objects.bulk_create(instances)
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
    """Auto generate room list, bulk_create can result in the IntegrityError
    cause: "ORM validation and save method are not working."
    (service reload required)"""
    def post(self, request):
        count = int(request.data.get('count', 5))

        room_types = list(RoomType.objects.all())
        if not room_types:
            return Response(
                {"detail": "RoomType еще не создан."},
                status=status.HTTP_400_BAD_REQUEST
            )
        rooms_list = generate_rooms_list(room_types, count)
        instances = [HotelRoom(**item) for item in rooms_list]
        created_rooms = HotelRoom.objects.bulk_create(instances)
        serializer = HotelRoomSerializer(created_rooms, many=True)
        return Response(
            {"rooms": serializer.data},
            status=status.HTTP_201_CREATED
        )
