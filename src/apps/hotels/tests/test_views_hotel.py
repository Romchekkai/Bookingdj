import pytest
from django.urls import reverse

from apps.hotels.models import HotelRoom
from apps.hotels.tests.factories import RoomTypeFactory

pytestmark = pytest.mark.django_db

class TestCreateHotelRoomApiView:
    def test_create_hotel_room_success(self, api_client):
        room_type = RoomTypeFactory.create()
        url = reverse("room_create")

        response = api_client.post(
            url,
            {
                "number": 12,
                "room_type": room_type.type_id,
                "cost_per_night": 1000,
                "is_available": True,
                "photo": "",
            },
            format="json",
        )

        assert response.status_code == 201
        assert HotelRoom.objects.count() == 1
        hotel = HotelRoom.objects.first()
        assert hotel.room_type.bed_numbers == 2
        assert hotel.number == 12

    def test_create_hotel_room_invalid_room_type(self, api_client):
        room_type = 1000
        url = reverse("room_create")

        response = api_client.post(
            url,
            {
                "number": 12,
                "room_type": room_type,
                "cost_per_night": 1000,
                "is_available": True,
                "photo": "",
            },
            format="json",
        )

        assert response.status_code == 400

    def test_create_hotel_room_missing_required_fields(self, api_client):
        url = reverse('room_create')
        room_type = RoomTypeFactory.create()

        response = api_client.post(
            url,
            {
                "room_type": room_type.type_id,
                "cost_per_night": 1000,
                "is_available": True,
            },
            format="json",
        )

        assert response.status_code == 400

class TestDeleteHotelRoomApiView:
    def test_delete_hotel_room_success(self, api_client):
        room_type = RoomTypeFactory.create()
        room =  HotelRoom.objects.create(number=12,
                                         room_type=room_type,
                                         cost_per_night=1000,
                                         is_available=True,
                                         photo="",)

        url = reverse("room_delete", kwargs={'pk': room.id})

        response = api_client.delete(url)

        assert response.status_code == 204
        assert HotelRoom.objects.count() == 0

    def test_delete_nonexistent_hotel_room(self, api_client):
        fake_id = "00000000-0000-0000-0000-000000000000"
        url = reverse('room_delete', kwargs={'pk': fake_id})

        response = api_client.delete(url)

        assert response.status_code == 404

class TestHotelRoomListApiView:
    def test_list_all_rooms(self, api_client):
        room_type = RoomTypeFactory.create()
        HotelRoom.objects.create(
            number=12,
            room_type=room_type,
            cost_per_night=1000,
            is_available=True,
            photo="",)

        url = reverse('room_list')
        response = api_client.get(url)

        assert response.status_code == 200
        assert len(response.data) == 1

    def test_list_hotel_rooms_sorted_by_created_at(self, api_client):
        room_type = RoomTypeFactory.create()
        room = HotelRoom.objects.create(
            number=12,
            room_type=room_type,
            cost_per_night=1000,
            is_available=True,
            photo="",
        )
        room2 = HotelRoom.objects.create(
            number=121,
            room_type=room_type,
            cost_per_night=1000,
            is_available=True,
            photo="",
        )

        url = reverse('room_list')
        response = api_client.get(url)

        ids_in_order = [item['id'] for item in response.data]
        assert ids_in_order == [str(room.id), str(room2.id)]
