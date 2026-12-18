from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class Car(models.Model):
    CATEGORIES = [('Sedan', 'Sedan'), ('SUV', 'SUV'), ('MPV', 'MPV')]
    name = models.CharField('nama', max_length=100)
    category = models.CharField('kategori', max_length=10, choices=CATEGORIES)
    price_per_day = models.PositiveIntegerField('harga per hari')
    seats = models.PositiveSmallIntegerField('jumlah kursi', default=5)
    transmission = models.CharField('transmisi', max_length=10,
                                    choices=[('Manual', 'Manual'), ('Otomatis', 'Otomatis')])
    image = models.ImageField('foto', upload_to='cars/', blank=True)
    is_available = models.BooleanField('tersedia', default=True)

    class Meta:
        verbose_name = 'mobil'
        verbose_name_plural = 'mobil'

    def __str__(self):
        return self.name


class Booking(models.Model):
    STATUS = [('pending', 'Menunggu'), ('confirmed', 'Dikonfirmasi'),
              ('running', 'Berjalan'), ('done', 'Selesai'), ('cancel', 'Batal')]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='penyewa')
    car = models.ForeignKey(Car, on_delete=models.PROTECT, verbose_name='mobil')
    phone = models.CharField('no. WhatsApp', max_length=20)
    pickup = models.CharField('lokasi ambil', max_length=150)
    start_date = models.DateField('mulai')
    end_date = models.DateField('selesai')
    with_driver = models.BooleanField('dengan sopir', default=False)
    total_price = models.PositiveIntegerField('total', default=0, editable=False)
    status = models.CharField(max_length=10, choices=STATUS, default='pending')
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created']
        verbose_name = 'pesanan'
        verbose_name_plural = 'pesanan'

    @property
    def days(self):
        return max(1, (self.end_date - self.start_date).days)

    def clean(self):
        if not (self.start_date and self.end_date and self.car_id):
            return
        if self.end_date <= self.start_date:
            raise ValidationError('Tanggal selesai harus setelah tanggal mulai.')
        clash = (Booking.objects
                 .filter(car=self.car, start_date__lt=self.end_date, end_date__gt=self.start_date)
                 .exclude(status__in=['cancel', 'done'])
                 .exclude(pk=self.pk))
        if clash.exists():
            raise ValidationError('Mobil ini sudah dipesan di tanggal tersebut.')

    def save(self, *args, **kwargs):
        fee = settings.DRIVER_FEE if self.with_driver else 0
        self.total_price = self.days * (self.car.price_per_day + fee)
        super().save(*args, **kwargs)

    def __str__(self):
        return f'#{self.pk} {self.car} - {self.user}'