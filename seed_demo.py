from datetime import date, timedelta
from django.contrib.auth.models import User
from django.utils import timezone
from core.models import Booking, Car

u, _ = User.objects.get_or_create(username='budi')
u.set_password('budi12345')
u.save()

today = date.today()
cars = list(Car.objects.all())

# (index mobil, mulai, selesai, status, dengan sopir, dibuat berapa hari lalu)
data = [
    (0, -6, -4, 'done', 0, 6),
    (1, -5, -2, 'done', 1, 5),
    (2, -3, 0, 'done', 0, 3),
    (4, -1, 2, 'running', 0, 2),
    (5, 3, 5, 'confirmed', 1, 1),
]
for ci, s, e, st, drv, ago in data:
    b = Booking.objects.create(
        user=u, car=cars[ci], phone='081234567890', pickup='Bandara SIM',
        start_date=today + timedelta(s), end_date=today + timedelta(e),
        with_driver=bool(drv), status=st)
    Booking.objects.filter(pk=b.pk).update(created=timezone.now() - timedelta(days=ago))
print('Data demo dibuat')