from django.http import HttpResponse
from django.shortcuts import render

# Create your views here.
def users_page(request):
    return HttpResponse("<p>Hello, world. You're at the users page.</p>")