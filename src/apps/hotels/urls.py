from django.urls import path

from .views import (
    HotelRoomApiView,
    HotelRoomCreateView,
    HotelRoomDeleteView,
    HotelRoomGenerateView,
    RoomTypeListView,
    RoomTypesListGenerateView,
)

urlpatterns = [
    path('generate_room_types/', RoomTypesListGenerateView.as_view()),
    path('room_types/', RoomTypeListView.as_view()),
    path('rooms/', HotelRoomApiView.as_view(), name='room_list'),
    path('rooms/create/', HotelRoomCreateView.as_view(), name='room_create'),
    path('rooms/generate/', HotelRoomGenerateView.as_view()),
    path('rooms/<uuid:pk>/', HotelRoomDeleteView.as_view(), name='room_delete'),
]
