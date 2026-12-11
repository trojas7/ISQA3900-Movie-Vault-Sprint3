
from datetime import date

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from catalog.models import Movie, MovieCopy, Booking
from .cart import Cart


@login_required
@require_POST
def cart_add(request, movie_id):
    """Add an available movie and rental date to the cart."""

    movie = get_object_or_404(Movie, id=movie_id)
    rental_date = request.POST.get('rental_date')

    try:
        selected_date = date.fromisoformat(rental_date)
    except (ValueError, TypeError):
        messages.error(request, 'Please select a valid rental date.')
        return redirect(movie.get_absolute_url())

    if selected_date < date.today():
        messages.error(request, 'Rental date cannot be in the past.')
        return redirect(movie.get_absolute_url())

    booked_copy_ids = Booking.objects.filter(
        rental_date=selected_date
    ).values_list('movie_copy_id', flat=True)

    available_copies = MovieCopy.objects.filter(
        movie=movie,
        status='a'
    ).exclude(
        id__in=booked_copy_ids
    )

    if not available_copies.exists():
        messages.error(
            request,
            f'No copies of {movie.title} are available '
            f'for {selected_date}.'
        )
        return redirect(movie.get_absolute_url())

    cart = Cart(request)
    cart.add(movie, selected_date)

    messages.success(
        request,
        f'{movie.title} was added to your cart '
        f'for {selected_date}.'
    )

    return redirect(movie.get_absolute_url())


@login_required
@require_POST
def cart_remove(request, item_key):
    """Remove a movie from the shopping cart."""

    cart = Cart(request)
    cart.remove(item_key)

    messages.success(
        request,
        'Movie removed from your cart.'
    )

    return redirect('cart_detail')

@login_required
def cart_detail(request):
    cart = Cart(request)
    return render(request, 'cart/detail.html', {'cart': cart})
