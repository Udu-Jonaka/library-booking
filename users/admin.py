from django.contrib import admin
from .models import Customer


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ('get_full_name', 'get_email', 'phone_number')
    search_fields = ('user__first_name', 'user__last_name', 'user__email')

    @admin.display(description='Full Name')
    def get_full_name(self, obj):
        return obj.user.get_full_name()

    @admin.display(description='Email')
    def get_email(self, obj):
        return obj.user.email