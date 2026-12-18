from datetime import date

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import BookingForm, RegisterForm
from .models import Booking, Car

LOCATIONS = ['Bandara Sultan Iskandar Muda', 'Banda Aceh kota', 'Antar ke alamat saya']


def home(request):
    cat = request.GET.get('k', '')
    mulai = request.GET.get('mulai', '')
    selesai = request.GET.get('selesai', '')
    lokasi = request.GET.get('lokasi', '')

    cars = Car.objects.filter(is_available=True)
    if cat:
        cars = cars.filter(category=cat)

    # Pencarian berdasarkan tanggal: sembunyikan mobil yang sudah dipesan di rentang itu
    try:
        d1 = date.fromisoformat(mulai)
        d2 = date.fromisoformat(selesai)
    except ValueError:
        d1 = d2 = None
    searched = bool(d1 and d2 and d2 > d1)
    if searched:
        busy = (Booking.objects
                .filter(start_date__lt=d2, end_date__gt=d1)
                .exclude(status__in=['cancel', 'done'])
                .values_list('car_id', flat=True))
        cars = cars.exclude(pk__in=busy)

    return render(request, 'core/home.html', {
        'cars': cars,
        'cat': cat,
        'cats': ['Sedan', 'SUV', 'MPV'],
        'mulai': mulai,
        'selesai': selesai,
        'lokasi': lokasi,
        'locations': LOCATIONS,
        'searched': searched,
        'd1': d1,
        'd2': d2,
        'today': date.today().isoformat(),
    })


def car_detail(request, pk):
    car = get_object_or_404(Car, pk=pk, is_available=True)
    if request.method == 'POST':
        if not request.user.is_authenticated:
            return redirect(f'/akun/login/?next={request.path}')
        form = BookingForm(request.POST, instance=Booking(car=car, user=request.user))
        if form.is_valid():
            form.save()
            messages.success(request, 'Pesanan terkirim. Admin akan segera mengonfirmasi.')
            return redirect('my_bookings')
    else:
        # Isi otomatis dari kotak pencarian di beranda
        form = BookingForm(initial={
            'start_date': request.GET.get('mulai', ''),
            'end_date': request.GET.get('selesai', ''),
            'pickup': request.GET.get('lokasi', ''),
        })
    return render(request, 'core/detail.html', {
        'car': car,
        'form': form,
        'driver_fee': settings.DRIVER_FEE,
    })


@login_required
def my_bookings(request):
    bookings = Booking.objects.filter(user=request.user).select_related('car')
    return render(request, 'core/bookings.html', {
        'bookings': bookings,
        'wa_number': settings.WA_NUMBER,
    })


@login_required
@require_POST
def cancel_booking(request, pk):
    booking = get_object_or_404(Booking, pk=pk, user=request.user, status='pending')
    booking.status = 'cancel'
    booking.save()
    messages.info(request, 'Pesanan dibatalkan.')
    return redirect('my_bookings')


def register(request):
    form = RegisterForm(request.POST or None)
    if form.is_valid():
        user = form.save()
        login(request, user)
        return redirect('home')
    return render(request, 'registration/register.html', {'form': form})