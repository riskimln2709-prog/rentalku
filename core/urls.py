from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('mobil/<int:pk>/', views.car_detail, name='car_detail'),
    path('pesanan/', views.my_bookings, name='my_bookings'),
    path('pesanan/<int:pk>/batal/', views.cancel_booking, name='cancel_booking'),
    path('daftar/', views.register, name='register'),
]