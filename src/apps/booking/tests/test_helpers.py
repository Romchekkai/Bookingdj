from datetime import date

import pytest

from apps.booking.models import Booking
from apps.booking.views import get_total_cost_booking, is_reserved
from apps.hotels.tests.factories import HotelRoomFactory
from apps.users.tests.factories import UserFactory

pytestmark = pytest.mark.django_db


class TestIsReserved:
    def test_returns_false_when_no_bookings(self):
        room = HotelRoomFactory()

        reserved, occupied = is_reserved([str(room.id)], date(2026, 9, 10), date(2026, 9, 15))

        assert reserved is False
        assert occupied == set()

    def test_returns_true_on_exact_overlap(self):
        user = UserFactory()
        room = HotelRoomFactory()
        booking = Booking.objects.create(user=user, date_in=date(2026, 9, 10), date_out=date(2026, 9, 15))
        booking.rooms.add(room)

        reserved, occupied = is_reserved([str(room.id)], date(2026, 9, 10), date(2026, 9, 15))

        assert reserved is True
        assert str(room.id) in occupied

    def test_returns_true_on_partial_overlap(self):
        user = UserFactory()
        room = HotelRoomFactory()
        booking = Booking.objects.create(user=user, date_in=date(2026, 9, 10), date_out=date(2026, 9, 15))
        booking.rooms.add(room)

        # новая бронь начинается ДО окончания существующей
        reserved, occupied = is_reserved([str(room.id)], date(2026, 9, 12), date(2026, 9, 20))

        assert reserved is True

    def test_returns_false_when_dates_dont_overlap(self):
        user = UserFactory()
        room = HotelRoomFactory()
        booking = Booking.objects.create(user=user, date_in=date(2026, 9, 10), date_out=date(2026, 9, 15))
        booking.rooms.add(room)

        # бронь начинается ровно в день выезда предыдущей — не пересечение (строгое неравенство)
        reserved, occupied = is_reserved([str(room.id)], date(2026, 9, 15), date(2026, 9, 20))

        assert reserved is False

    def test_multiple_rooms_partially_occupied(self):
        user = UserFactory()
        room_a = HotelRoomFactory()
        room_b = HotelRoomFactory()
        booking = Booking.objects.create(
            user=user, date_in=date(2026, 9, 10), date_out=date(2026, 9, 15)
        )
        booking.rooms.add(room_a) 

        reserved, occupied = is_reserved(
            [str(room_a.id), str(room_b.id)], date(2026, 9, 10), date(2026, 9, 15)
        )

        assert reserved is True
        assert occupied == {str(room_a.id)}

    def test_ignores_bookings_for_other_rooms(self):
        user = UserFactory()
        room_a = HotelRoomFactory()
        room_b = HotelRoomFactory()
        booking = Booking.objects.create(user=user, date_in=date(2026, 9, 10), date_out=date(2026, 9, 15))
        booking.rooms.add(room_a)

        # проверяем комнату B, занята только A
        reserved, occupied = is_reserved([str(room_b.id)], date(2026, 9, 10), date(2026, 9, 15))

        assert reserved is False


class TestGetTotalCostBooking:
    def test_single_room(self):
        room = HotelRoomFactory(cost_per_night=3000)

        total = get_total_cost_booking([str(room.id)], total_days=5)

        assert total == 15000

    def test_multiple_rooms(self):
        room_a = HotelRoomFactory(cost_per_night=2000)
        room_b = HotelRoomFactory(cost_per_night=3000)

        total = get_total_cost_booking([str(room_a.id), str(room_b.id)], total_days=3)

        assert total == 15000  # (2000 + 3000) * 3

    def test_zero_days(self):
        room = HotelRoomFactory(cost_per_night=3000)

        total = get_total_cost_booking([str(room.id)], total_days=0)

        assert total == 0

    def test_get_total_cost_ignores_nonexistent_room(self):
        room = HotelRoomFactory(cost_per_night=3000)
        fake_id = "00000000-0000-0000-0000-000000000000"

        total = get_total_cost_booking([str(room.id), fake_id], total_days=2)

        assert total == 6000
