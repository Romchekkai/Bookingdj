import random

from apps.hotels.models import RoomType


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


def generate_rooms_list(room_types:list, count: int = 5) -> list[dict]:
    rooms = []
    for i in range(count):
        rooms.append(
            {
                "number": random.randint(100, 999),
                "room_type": random.choice(room_types),
                "cost_per_night": random.randint(1500, 10000),
                "is_available": True,
                "photo": "",
            }
        )

    return rooms
