from django.core.exceptions import ValidationError
from django.db import models

from apps.core.models import BaseModel


# Create your models here.
class Booking(BaseModel):
    STATUS_CHOICES = [
        ("pending", "Ожидает подтверждения"),
        ("confirmed", "Подтверждено"),
        ("cancelled", "Отменено"),
        ("completed", "Завершено"),
    ]
    user = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='bookings')
    rooms = models.ManyToManyField('hotels.HotelRoom', related_name="bookings")
    date_in = models.DateField()
    date_out = models.DateField()
    total_days = models.PositiveSmallIntegerField(default=0, editable=False)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    total_cost = models.PositiveSmallIntegerField(default=0, editable=False)

    def clean(self):
        super().clean()
        if self.date_out <= self.date_in:
            raise ValidationError("Дата выезда должна быть позже даты заезда")

    def save(self, *args, **kwargs):
        self.total_days = (self.date_out - self.date_in).days  # сначала пересчитать
        self.full_clean(exclude=["total_days"])  # потом валидировать остальное
        super().save(*args, **kwargs)

