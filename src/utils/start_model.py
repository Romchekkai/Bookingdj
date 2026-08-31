# import uuid
#
# from django.core.exceptions import ValidationError
# from django.core.validators import MaxValueValidator, MinValueValidator, RegexValidator
# from django.db import models
#
# phone_validator = RegexValidator(
#     regex=r'^(\+7|8)\d{10}$',
#     message='Номер телефона должен начинаться с +7 или 8 и содержать 10 цифр после него. Пример: +79261234567 или 89261234567'
# )
#
# class BaseModel(models.Model):
#     id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
#     created_at = models.DateTimeField(auto_now_add=True)
#     updated_at = models.DateTimeField(auto_now=True)
#
#     class Meta:
#         abstract = True
#
# class User(BaseModel):
#     email = models.EmailField(unique=True)
#     username = models.CharField(max_length=100, blank=True)
#     phone = models.CharField(max_length=12, validators=[phone_validator])
#     age = models.PositiveSmallIntegerField(
#         validators=[MinValueValidator(14), MaxValueValidator(100)]
#     )
#
#     def clean(self):
#         super().clean()
#         if self.phone.startswith("8"):
#             self.phone = "+7" + self.phone[1:]
#
#     def save(self, *args, **kwargs):
#         self.full_clean()
#         super().save(*args, **kwargs)
#
# class RoomType(models.Model):
#     type_id = models.PositiveSmallIntegerField(default=0)
#     name = models.CharField(max_length=100)
#     bad_numbers = models.PositiveSmallIntegerField(default=1)
#     max_numbers_of_guests = models.PositiveSmallIntegerField(default=1)
#
# class HotelRoom(BaseModel):
#     room_type = models.ForeignKey(RoomType, on_delete=models.PROTECT, related_name="rooms")
#     cost_per_night = models.PositiveSmallIntegerField(default=2000)
#     is_available = models.BooleanField(default=False)
#     photo = models.ImageField(blank=True)
#
# class Booking(BaseModel):
#     STATUS_CHOICES = [
#         ("pending", "Ожидает подтверждения"),
#         ("confirmed", "Подтверждено"),
#         ("cancelled", "Отменено"),
#         ("completed", "Завершено"),
#     ]
#     user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookings')
#     rooms = models.ManyToManyField(HotelRoom, related_name="bookings")
#     date_in = models.DateField()
#     date_out = models.DateField()
#     total_days = models.PositiveSmallIntegerField(default=0, editable=False)
#     status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
#
#     def clean(self):
#         super().clean()
#         if self.date_out <= self.date_in:
#             raise ValidationError("Дата выезда должна быть позже даты заезда")
#
#     def save(self, *args, **kwargs):
#         self.full_clean()
#         self.total_days = (self.date_out - self.date_in).days
#         super().save(*args, **kwargs)
#
#

