from django.urls import path

from .views import (
    BookingListApiView,
    BookingListByRoomApiView,
    CreateBookingApiView,
    DeleteBookingApiView,
)

urlpatterns = [
    path('booking/', CreateBookingApiView.as_view(), name='create_booking'),
    path('booking/list/', BookingListApiView.as_view(), name='booking_list'),
    path('booking/room/<int:room_number>/', BookingListByRoomApiView.as_view(),
         name='booking_list_by_room'),
    path('booking/<uuid:pk>/', DeleteBookingApiView.as_view(), name='delete_booking'),
]