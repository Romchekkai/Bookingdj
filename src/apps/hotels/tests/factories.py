import factory

from apps.hotels.models import HotelRoom, RoomType


class RoomTypeFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = RoomType

    type_id = factory.Sequence(lambda n: n + 1)
    name = factory.Sequence(lambda n: f"Тип {n}")
    bed_numbers = 2


class HotelRoomFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = HotelRoom

    number = factory.Sequence(lambda n: 100 + n)
    room_type = factory.SubFactory(RoomTypeFactory)
    cost_per_night = 3000
    is_available = True
