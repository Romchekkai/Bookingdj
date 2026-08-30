import pytest

from apps.hotels.serializers import HotelRoomSerializer
from apps.hotels.tests.factories import HotelRoomFactory, RoomTypeFactory

pytestmark = pytest.mark.django_db


class TestHotelRoomSerializer:
    def test_valid_data_passes(self):
        room_type = RoomTypeFactory()
        data = {
            "number": 101,
            "room_type": str(room_type.id),
            "cost_per_night": 3000,
            "is_available": True,
            "photo": "",
        }

        serializer = HotelRoomSerializer(data=data)

        assert serializer.is_valid(), serializer.errors

    def test_duplicate_number_is_rejected(self):
        existing_room = HotelRoomFactory(number=101)
        room_type = RoomTypeFactory()
        data = {
            "number": 101,  # дубликат
            "room_type": str(room_type.id),
            "cost_per_night": 3000,
        }

        serializer = HotelRoomSerializer(data=data)

        assert not serializer.is_valid()
        assert "number" in serializer.errors
        assert "уже существует" in str(serializer.errors["number"][0])

    def test_nonexistent_room_type_is_rejected(self):
        fake_room_type_id = "00000000-0000-0000-0000-000000000000"
        data = {
            "number": 202,
            "room_type": fake_room_type_id,
            "cost_per_night": 3000,
        }

        serializer = HotelRoomSerializer(data=data)

        assert not serializer.is_valid()
        assert "room_type" in serializer.errors

    def test_unique_number_across_different_rooms_is_allowed(self):
        HotelRoomFactory(number=101)
        room_type = RoomTypeFactory()
        data = {
            "number": 102,  # другой номер — не конфликтует
            "room_type": str(room_type.id),
            "cost_per_night": 3000,
        }

        serializer = HotelRoomSerializer(data=data)

        assert serializer.is_valid(), serializer.errors

    def test_serialization_output_contains_expected_fields(self):
        room = HotelRoomFactory(number=303, cost_per_night=4500)

        serializer = HotelRoomSerializer(room)

        assert serializer.data["number"] == 303
        assert serializer.data["cost_per_night"] == 4500
        assert "id" in serializer.data
        assert "created_at" in serializer.data