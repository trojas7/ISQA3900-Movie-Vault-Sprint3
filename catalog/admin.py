
from django.contrib import admin
from .models import Movie, Director, Genre, MovieCopy, Booking


# Register Movie, Director, and Genre
admin.site.register(Movie)
admin.site.register(Director)
admin.site.register(Genre)


# Manage movie copies and availability
@admin.register(MovieCopy)
class MovieCopyAdmin(admin.ModelAdmin):
    list_display = (
        'movie',
        'format',
        'status',
        'renter',
        'due_back',
        'id',
    )

    list_filter = (
        'status',
        'format',
        'due_back',
    )

    search_fields = (
        'movie__title',
        'renter__username',
    )

    fieldsets = (
        (None, {
            'fields': (
                'movie',
                'format',
                'id',
            )
        }),
        ('Rental Information', {
            'fields': (
                'status',
                'due_back',
                'renter',
            )
        }),
    )


# Manage and review movie bookings
@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = (
        'customer',
        'movie_title',
        'rental_date',
        'confirmation_number',
        'created_at',
    )

    list_filter = (
        'rental_date',
        'created_at',
    )

    search_fields = (
        'customer__username',
        'customer__email',
        'movie_copy__movie__title',
        'confirmation_number',
    )

    readonly_fields = (
        'confirmation_number',
        'created_at',
    )

    ordering = ('-created_at',)

    def movie_title(self, obj):
        return obj.movie_copy.movie.title

    movie_title.short_description = 'Movie'
