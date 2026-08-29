from django.urls import path

from .views import GenerateUsersView

urlpatterns = [
    path('generate_users/', GenerateUsersView.as_view()),
]