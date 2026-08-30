import structlog
from rest_framework import serializers

from apps.hotels.models import HotelRoom, RoomType

logger = structlog.get_logger(__name__)

class RoomTypesSerializer(serializers.ModelSerializer):
    class Meta:
        model = RoomType
        fields = '__all__'

class HotelRoomSerializer(serializers.ModelSerializer):
    class Meta:
        model = HotelRoom
        fields = '__all__'
        read_only_fields = ["id", "created_at"]

    def validate_number(self, value):
        if HotelRoom.objects.filter(number=value).exists():
            logger.warning("hotel_room_duplicate_number", number=value)
            raise serializers.ValidationError(f"Номер отеля с number={value} уже существует.")
        return value

    def validate_room_type(self, value):
        """To check the validity of room_type"""
        if not RoomType.objects.filter(id=value.id).exists():
            logger.warning("hotel_room_invalid_room_type", room_type_id=str(value.id))
            raise serializers.ValidationError(f"Тип комнаты с id={value.id} не существует.")
        return value


