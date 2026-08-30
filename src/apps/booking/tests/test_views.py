from datetime import date

import pytest
from django.urls import reverse

from apps.booking.models import Booking
from apps.hotels.tests.factories import HotelRoomFactory
from apps.users.tests.factories import UserFactory

pytestmark = pytest.mark.django_db


class TestCreateBookingApiView:
    def test_create_booking_success(self, api_client):
        user = UserFactory()
        room = HotelRoomFactory(cost_per_night=3000)
        url = reverse('create_booking')

        response = api_client.post(url, {
            "user_id": str(user.id),
            "date_in": "2026-09-10",
            "date_out": "2026-09-15",
            "room_ids": [str(room.id)],
        }, format='json')

        assert response.status_code == 201
        assert Booking.objects.count() == 1
        booking = Booking.objects.first()
        assert booking.total_days == 5
        assert booking.total_cost == 15000

    def test_create_booking_invalid_date_format(self, api_client):
        user = UserFactory()
        room = HotelRoomFactory()
        url = reverse('create_booking')

        response = api_client.post(url, {
            "user_id": str(user.id),
            "date_in": "10-09-2026",
            "date_out": "2026-09-15",
            "room_ids": [str(room.id)],
        }, format='json')

        assert response.status_code == 400

    def test_create_booking_missing_required_fields(self, api_client):
        url = reverse('create_booking')

        response = api_client.post(url, {
            "date_in": "2026-09-10",
            "date_out": "2026-09-15",
        }, format='json')

        assert response.status_code == 400

    def test_create_booking_nonexistent_room(self, api_client):
        user = UserFactory()
        url = reverse('create_booking')
        fake_room_id = "00000000-0000-0000-0000-000000000000"

        response = api_client.post(url, {
            "user_id": str(user.id),
            "date_in": "2026-09-10",
            "date_out": "2026-09-15",
            "room_ids": [fake_room_id],
        }, format='json')

        assert response.status_code == 400
        assert Booking.objects.count() == 0

    def test_create_booking_rejects_occupied_room(self, api_client):
        user = UserFactory()
        room = HotelRoomFactory()
        url = reverse('create_booking')

        api_client.post(url, {
            "user_id": str(user.id),
            "date_in": "2026-09-10",
            "date_out": "2026-09-15",
            "room_ids": [str(room.id)],
        }, format='json')

        response = api_client.post(url, {
            "user_id": str(user.id),
            "date_in": "2026-09-12",
            "date_out": "2026-09-18",
            "room_ids": [str(room.id)],
        }, format='json')

        assert response.status_code == 400
        assert response.data['status'] == 'reserved'
        assert str(room.id) in response.data['reserved_rooms']


class TestDeleteBookingApiView:
    def test_delete_booking_success(self, api_client):
        user = UserFactory()
        room = HotelRoomFactory()
        booking = Booking.objects.create(user=user, date_in=date(2026, 9, 10), date_out=date(2026, 9, 15))
        booking.rooms.add(room)
        url = reverse('delete_booking', kwargs={'pk': booking.id})

        response = api_client.delete(url)

        assert response.status_code == 204
        assert Booking.objects.count() == 0

    def test_delete_nonexistent_booking(self, api_client):
        fake_id = "00000000-0000-0000-0000-000000000000"
        url = reverse('delete_booking', kwargs={'pk': fake_id})

        response = api_client.delete(url)

        assert response.status_code == 404


class TestBookingListApiView:
    def test_list_all_bookings(self, api_client):
        user = UserFactory()
        room = HotelRoomFactory()
        booking = Booking.objects.create(user=user, date_in=date(2026, 9, 10), date_out=date(2026, 9, 15))
        booking.rooms.add(room)

        url = reverse('booking_list')
        response = api_client.get(url)

        assert response.status_code == 200
        assert len(response.data) == 1

    def test_list_bookings_sorted_by_created_at(self, api_client):
        user = UserFactory()
        room = HotelRoomFactory()

        booking_first = Booking.objects.create(user=user, date_in=date(2026, 10, 1), date_out=date(2026, 10, 5))
        booking_first.rooms.add(room)
        booking_second = Booking.objects.create(user=user, date_in=date(2026, 9, 1), date_out=date(2026, 9, 5))
        booking_second.rooms.add(room)

        url = reverse('booking_list')
        response = api_client.get(url)

        ids_in_order = [item['id'] for item in response.data]
        assert ids_in_order == [str(booking_first.id), str(booking_second.id)]

class TestBookingListByRoomApiView:
    def test_list_bookings_by_room(self, api_client):
        user = UserFactory()
        room = HotelRoomFactory()
        booking = Booking.objects.create(user=user, date_in=date(2026, 9, 10), date_out=date(2026, 9, 15))
        booking.rooms.add(room)

        url = reverse('booking_list_by_room', kwargs={'room_id': room.id})
        response = api_client.get(url)

        assert response.status_code == 200
        assert len(response.data) == 1
        assert response.data[0]['id'] == str(booking.id)

    def test_list_bookings_sorted_by_date_in(self, api_client):
        user = UserFactory()
        room = HotelRoomFactory()

        booking_later = Booking.objects.create(user=user, date_in=date(2026, 10, 1), date_out=date(2026, 10, 5))
        booking_later.rooms.add(room)
        booking_earlier = Booking.objects.create(user=user, date_in=date(2026, 9, 1), date_out=date(2026, 9, 5))
        booking_earlier.rooms.add(room)

        url = reverse('booking_list_by_room', kwargs={'room_id': room.id})
        response = api_client.get(url)

        dates = [item['date_in'] for item in response.data]
        assert dates == sorted(dates)

    def test_ignores_bookings_for_other_rooms(self, api_client):
        user = UserFactory()
        room_a = HotelRoomFactory()
        room_b = HotelRoomFactory()
        booking = Booking.objects.create(user=user, date_in=date(2026, 9, 10), date_out=date(2026, 9, 15))
        booking.rooms.add(room_a)

        url = reverse('booking_list_by_room', kwargs={'room_id': room_b.id})
        response = api_client.get(url)

        assert response.status_code == 200
        assert len(response.data) == 0

    def test_nonexistent_room_returns_empty_list(self, api_client):
        fake_room_id = "00000000-0000-0000-0000-000000000000"
        url = reverse('booking_list_by_room', kwargs={'room_id': fake_room_id})

        response = api_client.get(url)

        assert response.status_code == 200
        assert response.data == []
