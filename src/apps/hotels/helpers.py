import random

from apps.hotels.models import HotelRoom


def generate_room_type_list():
    room_type_list = []
    room_type_list.extend(
        [
            {
                "type_id": 1,
                "name": "standard",
                "bed_numbers": 1,
                "max_numbers_of_guests": 2,
            },
            {
                "type_id": 2,
                "name": "deluxe",
                "bed_numbers": 2,
                "max_numbers_of_guests": 4,
            },
            {
                "type_id": 3,
                "name": "suite",
                "bed_numbers": 3,
                "max_numbers_of_guests": 5,
            },
        ]
    )
    return room_type_list


def generate_rooms_list(room_types, count):
    existing_numbers = set(HotelRoom.objects.values_list('number', flat=True))
    rooms = []
    number = 100
    while len(rooms) < count:
        number += 1
        if number in existing_numbers:
            continue
        rooms.append({
            "number": number,
            "room_type": random.choice(room_types),
            "cost_per_night": random.randint(1500, 10000),
            "is_available": random.choice([True, False]),
            "photo": "",
        })
        existing_numbers.add(number)
    return rooms
