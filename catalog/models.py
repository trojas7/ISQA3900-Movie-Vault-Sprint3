
from django.db import models
from django.urls import reverse
from django.contrib.auth.models import User
from datetime import date
import uuid


class Genre(models.Model):
    """Model representing a movie genre."""

    name = models.CharField(
        max_length=200,
        help_text='Enter a movie genre (e.g. Horror, Comedy, Action)'
    )

    def __str__(self):
        """String for representing the Genre object."""
        return self.name


class Director(models.Model):
    """Model representing a movie director."""

    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    date_of_birth = models.DateField(null=True, blank=True)
    date_of_death = models.DateField('Died', null=True, blank=True)

    director_image = models.ImageField(
        upload_to='images/',
        null=True,
        blank=True
    )

    class Meta:
        ordering = ['last_name', 'first_name']

    def get_absolute_url(self):
        """Returns the URL to access a particular director."""
        return reverse('director_detail', args=[str(self.id)])

    def __str__(self):
        """String for representing the Director object."""
        return f'{self.last_name}, {self.first_name}'


class Movie(models.Model):
    """Model representing a movie."""

    title = models.CharField(max_length=200)

    director = models.ForeignKey(
        Director,
        on_delete=models.RESTRICT,
        null=True
    )

    summary = models.TextField(
        max_length=1000,
        help_text='Enter a brief description of the movie'
    )

    release_year = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text='Enter the year the movie was released'
    )

    runtime = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text='Enter the movie runtime in minutes'
    )

    genre = models.ManyToManyField(
        Genre,
        help_text='Select a genre for this movie'
    )

    movie_image = models.ImageField(
        upload_to='images/',
        null=True,
        blank=True
    )

    def __str__(self):
        """String for representing the Movie object."""
        return self.title

    def get_absolute_url(self):
        """Returns the URL to access a detail record for this movie."""
        return reverse('movie_detail', args=[str(self.id)])


class MovieCopy(models.Model):
    """
    Model representing a specific physical copy of a movie
    that can be rented.
    """

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        help_text='Unique ID for this particular movie copy'
    )

    movie = models.ForeignKey(
        Movie,
        on_delete=models.RESTRICT,
        null=True
    )

    format = models.CharField(
        max_length=50,
        help_text='Movie format (e.g. DVD, Blu-ray, 4K UHD)'
    )

    due_back = models.DateField(
        null=True,
        blank=True
    )

    RENTAL_STATUS = (
        ('m', 'Maintenance'),
        ('r', 'Rented'),
        ('a', 'Available'),
        ('h', 'On Hold'),
    )

    status = models.CharField(
        max_length=1,
        choices=RENTAL_STATUS,
        blank=True,
        default='a',
        help_text='Movie availability'
    )

    renter = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    @property
    def is_overdue(self):
        """Determines if the movie is overdue."""
        return bool(
            self.due_back and date.today() > self.due_back
        )

    class Meta:
        ordering = ['due_back']
        verbose_name = 'movie copy'
        verbose_name_plural = 'movie copies'

    def __str__(self):
        """String for representing the MovieCopy object."""
        return f'{self.id} ({self.movie.title})'


class Booking(models.Model):
    """Store movie rental bookings for specific dates."""

    order = models.ForeignKey(
        'orders.Order',
        on_delete=models.CASCADE,
        related_name='bookings',
        null=True,
        blank=True
    )

    confirmation_number = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False
    )

    customer = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    movie_copy = models.ForeignKey(
        MovieCopy,
        on_delete=models.RESTRICT
    )

    rental_date = models.DateField()

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f'{self.customer.username} - {self.movie_copy.movie.title}'

    class Meta:
        ordering = ['-created_at']
        constraints = [
            models.UniqueConstraint(
                fields=['movie_copy', 'rental_date'],
                name='unique_movie_copy_rental_date'
            )
        ]
