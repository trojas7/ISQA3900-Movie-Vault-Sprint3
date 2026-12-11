
import logging
from datetime import date

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.db import IntegrityError, transaction
from django.shortcuts import render, redirect

from cart.cart import Cart
from catalog.models import Booking, MovieCopy
from .models import Order


logger = logging.getLogger(__name__)


class BookingUnavailable(Exception):
    """Raised when a movie cannot be booked."""


def send_rental_confirmation(order):
    """Send an email for a successfully completed rental."""

    customer = order.customer

    if not customer.email:
        logger.warning(
            "No email address for rental order %s",
            order.pk
        )
        return

    bookings = Booking.objects.filter(
        order=order
    ).select_related(
        'movie_copy__movie'
    )

    subject = "Movie Vault - Rental Confirmation"

    message = (
        f"Hello {customer.username},\n\n"
        "Thank you for renting from Movie Vault!\n\n"
        "Your movie rental has been confirmed.\n\n"
        f"Confirmation Number: {order.confirmation_number}\n"
        f"Order Date: {order.created_at:%B %d, %Y}\n\n"
        "YOUR RENTAL DETAILS\n"
        "-----------------------------\n"
    )

    for booking in bookings:
        message += (
            f"Movie: {booking.movie_copy.movie.title}\n"
            f"Format: {booking.movie_copy.format}\n"
            f"Rental Date: {booking.rental_date:%B %d, %Y}\n\n"
        )

    message += (
        "You can view your rental history by logging "
        "into Movie Vault and selecting My Rentals.\n\n"
        "Thank you for choosing Movie Vault!\n\n"
        "Movie Vault Team"
    )

    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[customer.email],
            fail_silently=False
        )
    except Exception:
        logger.exception(
            "Email delivery failed for order %s",
            order.pk
        )


@login_required
def order_create(request):
    """Review the cart and confirm movie rentals."""

    cart = Cart(request)

    if len(cart) == 0:
        messages.error(
            request,
            'Your shopping cart is empty.'
        )
        return redirect('cart_detail')

    if request.method == 'POST':
        try:
            with transaction.atomic():

                items = list(cart)

                if len(items) != len(cart):
                    raise BookingUnavailable(
                        'A movie in your cart no longer exists.'
                    )

                movie_ids = sorted(
                    {item['movie'].id for item in items}
                )

                copies = list(
                    MovieCopy.objects.select_for_update()
                    .filter(movie_id__in=movie_ids)
                    .order_by('pk')
                )

                reserved = set()
                selections = []

                for item in items:
                    movie = item['movie']

                    try:
                        rental_date = date.fromisoformat(
                            item['rental_date']
                        )
                    except (TypeError, ValueError):
                        raise BookingUnavailable(
                            f'Invalid rental date for {movie.title}.'
                        )

                    if rental_date < date.today():
                        raise BookingUnavailable(
                            f'The rental date for {movie.title} '
                            f'is in the past.'
                        )

                    available_copy = None

                    for copy in copies:
                        if copy.movie_id != movie.id:
                            continue

                        if copy.status != 'a':
                            continue

                        if (copy.pk, rental_date) in reserved:
                            continue

                        already_booked = Booking.objects.filter(
                            movie_copy=copy,
                            rental_date=rental_date
                        ).exists()

                        if not already_booked:
                            available_copy = copy
                            break

                    if available_copy is None:
                        raise BookingUnavailable(
                            f'No copies of {movie.title} '
                            f'are available for {rental_date}.'
                        )

                    reserved.add(
                        (available_copy.pk, rental_date)
                    )

                    selections.append(
                        (available_copy, rental_date)
                    )

                order = Order.objects.create(
                    customer=request.user
                )

                for movie_copy, rental_date in selections:
                    Booking.objects.create(
                        order=order,
                        customer=request.user,
                        movie_copy=movie_copy,
                        rental_date=rental_date
                    )

        except BookingUnavailable as error:
            messages.error(request, str(error))
            return redirect('cart_detail')

        except IntegrityError:
            messages.error(
                request,
                'One or more movies are no longer available. '
                'Please review your cart and try again.'
            )
            return redirect('cart_detail')

        # Email only after the rental transaction succeeds.
        send_rental_confirmation(order)

        cart.clear()

        request.session['order_id'] = order.id

        return redirect('order_created')

    return render(
        request,
        'orders/order/create.html',
        {'cart': cart}
    )


@login_required
def order_created(request):
    """Display the confirmed rental order."""

    order_id = request.session.get('order_id')

    if not order_id:
        messages.error(
            request,
            'No recent rental confirmation was found.'
        )
        return redirect('cart_detail')

    order = Order.objects.filter(
        id=order_id,
        customer=request.user
    ).first()

    if order is None:
        messages.error(
            request,
            'The rental order could not be found.'
        )
        return redirect('cart_detail')

    return render(
        request,
        'orders/order/created.html',
        {'order': order}
    )


@login_required
def order_list(request):
    """Display rental orders for the logged-in customer."""

    orders = Order.objects.filter(
        customer=request.user
    ).prefetch_related(
        'bookings__movie_copy__movie'
    ).order_by('-created_at')

    return render(
        request,
        'orders/order/list.html',
        {'orders': orders}
    )
