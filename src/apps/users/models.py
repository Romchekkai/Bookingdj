from django.core.validators import MaxValueValidator, MinValueValidator, RegexValidator
from django.db import models

from apps.core.models import BaseModel

phone_validator = RegexValidator(
    regex=r'^(\+7|8)\d{10}$',
    message='Номер телефона должен начинаться с +7 или 8 и содержать 10 цифр после него. Пример: +79261234567 или 89261234567'
)

class User(BaseModel):
    email = models.EmailField(unique=True)
    username = models.CharField(max_length=100, blank=True)
    phone = models.CharField(max_length=12, validators=[phone_validator])
    age = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(14), MaxValueValidator(100)]
    )

    def clean(self):
        super().clean()
        if self.phone.startswith("8"):
            self.phone = "+7" + self.phone[1:]

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)
