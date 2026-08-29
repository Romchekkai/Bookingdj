from django.urls import path

from .views import (
    HotelRoomApiView,
    HotelRoomDeleteView,
    HotelRoomGenerateView,
    RoomTypeListView,
    RoomTypesListGenerateView,
)

urlpatterns = [
    path('generate_room_types/', RoomTypesListGenerateView.as_view()),
    path('room_types/', RoomTypeListView.as_view()),
    path('rooms/<uuid:pk>/', HotelRoomDeleteView.as_view()),
    path('rooms/', HotelRoomApiView.as_view()),
    path('rooms_generate/', HotelRoomGenerateView().as_view()),
]
