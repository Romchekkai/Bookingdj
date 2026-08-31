from django.db import models

from apps.core.models import BaseModel


# Create your models here.
class RoomType(models.Model):
    type_id = models.PositiveSmallIntegerField(default=0)
    name = models.CharField(max_length=100)
    bed_numbers = models.PositiveSmallIntegerField(default=1)
    max_numbers_of_guests = models.PositiveSmallIntegerField(default=1)

class HotelRoom(BaseModel):
    number = models.PositiveSmallIntegerField()
    room_type = models.ForeignKey(RoomType, on_delete=models.PROTECT, related_name="rooms")
    cost_per_night = models.PositiveSmallIntegerField(default=2000)
    is_available = models.BooleanField(default=False)
    photo = models.CharField(max_length=100,blank=True)

