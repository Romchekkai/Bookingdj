from django.urls import path

from .views import (
    BookingListApiView,
    CreateBookingApiView,
    DeleteBookingApiView,
)

urlpatterns = [
    path('booking/', CreateBookingApiView.as_view(), name='create_booking'),
    path('booking/',BookingListApiView.as_view(), name='booking_list'),
    path('booking/<uuid:pk>/', DeleteBookingApiView.as_view(), name='delete_booking'),
]