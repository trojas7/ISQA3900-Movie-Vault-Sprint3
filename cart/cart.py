
from datetime import date

from catalog.models import Movie


class Cart:
    """Session-based shopping cart for movie rentals."""

    def __init__(self, request):
        self.session = request.session

        cart = self.session.get('cart')

        if cart is None:
            cart = self.session['cart'] = {}

        self.cart = cart

    def add(self, movie, rental_date):
        """Add a movie and rental date to the cart."""

        if isinstance(rental_date, date):
            rental_date = rental_date.isoformat()

        item_key = f'{movie.id}_{rental_date}'

        self.cart[item_key] = {
            'movie_id': movie.id,
            'rental_date': rental_date,
        }

        self.save()

    def remove(self, item_key):
        """Remove an item from the cart."""

        if item_key in self.cart:
            del self.cart[item_key]
            self.save()

    def save(self):
        """Mark the session as modified."""
        self.session.modified = True

    def __iter__(self):
        """Return movie information for cart items."""

        for item_key, item in self.cart.items():
            try:
                movie = Movie.objects.get(
                    id=item['movie_id']
                )
            except Movie.DoesNotExist:
                continue

            yield {
                'item_key': item_key,
                'movie': movie,
                'rental_date': item['rental_date'],
            }

    def __len__(self):
        """Return the number of items in the cart."""
        return len(self.cart)

    def clear(self):
        """Remove all items after booking confirmation."""

        if 'cart' in self.session:
            del self.session['cart']
            self.save()
