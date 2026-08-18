from django.contrib import admin
from .models import Booking


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('customer', 'book', 'status', 'booking_date', 'due_date', 'returned_date')
    list_filter = ('status',)
    search_fields = ('customer__user__first_name', 'customer__user__last_name', 'book__title')
    list_editable = ('status',)
    ordering = ('-booking_date',)
    actions = ['mark_returned']

    @admin.action(description='Mark selected bookings as returned')
    def mark_returned(self, request, queryset):
        from django.utils import timezone
        for booking in queryset.filter(status__in=['BORROWED', 'OVERDUE']):
            booking.status = 'RETURNED'
            booking.returned_date = timezone.now().date()
            booking.save()
            booking.book.copies_available += 1
            booking.book.save()
        self.message_user(request, f'{queryset.count()} booking(s) marked as returned.')