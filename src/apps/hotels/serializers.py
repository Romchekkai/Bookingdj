from rest_framework import serializers

from apps.hotels.models import HotelRoom, RoomType


class RoomTypesSerializer(serializers.ModelSerializer):
    class Meta:
        model = RoomType
        fields = '__all__'

class HotelRoomSerializer(serializers.ModelSerializer):
    class Meta:
        model = HotelRoom
        fields = '__all__'
        read_only_fields = ["id", "created_at"]



