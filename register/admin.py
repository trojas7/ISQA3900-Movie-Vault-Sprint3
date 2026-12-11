
from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin
from catalog.models import Booking

User = get_user_model()


# Display customer bookings within their user account
class BookingInline(admin.TabularInline):
    model = Booking
    fk_name = 'customer'
    extra = 0

    fields = (
        'movie_copy',
        'rental_date',
        'confirmation_number',
    )

    readonly_fields = (
        'movie_copy',
        'rental_date',
        'confirmation_number',
    )

    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False


# Customize the existing Django Users administration
class CustomerAdmin(UserAdmin):
    inlines = [BookingInline]

    list_display = (
        'username',
        'email',
        'first_name',
        'last_name',
        'is_staff',
        'date_joined',
    )

    search_fields = (
        'username',
        'email',
        'first_name',
        'last_name',
    )


# Replace Django's default User admin registration
admin.site.unregister(User)
admin.site.register(User, CustomerAdmin)
