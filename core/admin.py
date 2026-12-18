from datetime import timedelta

from django.contrib import admin
from django.db.models import Count, Sum
from django.db.models.functions import TruncDate
from django.utils import timezone
from django.utils.html import format_html

from .models import Booking, Car

admin.site.site_header = 'RENTALKU'
admin.site.site_title = 'Admin RENTALKU'
admin.site.index_title = 'Dashboard'


@admin.register(Car)
class CarAdmin(admin.ModelAdmin):
    list_display = ('thumb', 'name', 'category', 'price_per_day', 'transmission', 'is_available')
    list_editable = ('price_per_day', 'is_available')
    list_filter = ('category', 'is_available')
    search_fields = ('name',)

    @admin.display(description='Foto')
    def thumb(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="height:40px;border-radius:8px">', obj.image.url)
        return '–'


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'car', 'start_date', 'end_date', 'total_price', 'status')
    list_editable = ('status',)
    list_filter = ('status', 'car')
    search_fields = ('user__username', 'phone')
    date_hierarchy = 'start_date'
    readonly_fields = ('total_price',)


# ---------- Data untuk dashboard ----------
def _short(v):
    """1250000 -> '1,3jt', 350000 -> '350rb'"""
    if v >= 1_000_000:
        return f'{v / 1_000_000:.1f}jt'.replace('.', ',')
    if v >= 1000:
        return f'{v // 1000}rb'
    return ''


_original_index = admin.site.index


def dashboard_index(request, extra_context=None):
    ctx = extra_context or {}
    today = timezone.localdate()

    revenue = (Booking.objects.filter(status__in=['running', 'done'])
               .aggregate(t=Sum('total_price'))['t'] or 0)
    ctx['stats'] = {
        'revenue': revenue,
        'pending': Booking.objects.filter(status='pending').count(),
        'active': Booking.objects.filter(status__in=['confirmed', 'running']).count(),
        'cars_free': Car.objects.filter(is_available=True).count(),
        'cars_all': Car.objects.count(),
        'total': Booking.objects.count(),
    }

    # Grafik: nilai pesanan (selain batal) per hari, 7 hari terakhir
    days = [today - timedelta(days=i) for i in range(6, -1, -1)]
    rows = (Booking.objects.exclude(status='cancel').filter(created__date__gte=days[0])
            .annotate(d=TruncDate('created')).values('d')
            .annotate(t=Sum('total_price')).order_by())
    by_day = {r['d']: r['t'] for r in rows}
    values = [by_day.get(d, 0) for d in days]
    peak = max(values) or 1
    ctx['chart'] = [
        {'label': d.strftime('%d/%m'), 'value': v, 'short': _short(v),
         'h': max(6, round(v * 100 / peak)) if v else 3}
        for d, v in zip(days, values)
    ]
    ctx['chart_total'] = sum(values)

    # Ringkasan status
    names = dict(Booking.STATUS)
    counts = {r['status']: r['n'] for r in
              Booking.objects.values('status').annotate(n=Count('id')).order_by()}
    total = sum(counts.values()) or 1
    ctx['status_rows'] = [
        {'key': k, 'label': names[k], 'n': counts.get(k, 0),
         'pct': round(counts.get(k, 0) * 100 / total)}
        for k in ['pending', 'confirmed', 'running', 'done', 'cancel']
    ]

    # Mobil terpopuler
    top = (Booking.objects.exclude(status='cancel').values('car__name')
           .annotate(n=Count('id')).order_by('-n')[:5])
    top_max = max([t['n'] for t in top], default=1)
    ctx['top_cars'] = [{'name': t['car__name'], 'n': t['n'], 'pct': round(t['n'] * 100 / top_max)} for t in top]

    ctx['recent'] = Booking.objects.select_related('user', 'car')[:6]
    ctx['today'] = today
    return _original_index(request, ctx)


admin.site.index = dashboard_index