from .models import Movie, Director, MovieCopy, Genre, Booking
from django.shortcuts import render, get_object_or_404, redirect
from django.views import generic
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic.edit import CreateView, UpdateView
from django.contrib import messages
from django.http import HttpResponseRedirect
from django.urls import reverse
import datetime


def index(request):
    """View function for the Movie Vault home page."""

    num_movies = Movie.objects.all().count()
    num_copies = MovieCopy.objects.all().count()

    # Available movie copies (status = 'a')
    num_copies_available = MovieCopy.objects.filter(
        status__exact='a'
    ).count()

    num_directors = Director.objects.count()

    # Number of visits to this view, as counted in the session variable.
    num_visits = request.session.get('num_visits', 0)
    request.session['num_visits'] = num_visits + 1

    context = {
        'num_movies': num_movies,
        'num_copies': num_copies,
        'num_copies_available': num_copies_available,
        'num_directors': num_directors,
        'num_visits': num_visits,
    }

    return render(
        request,
        'catalog/index.html',
        context=context
    )

class MovieListView(generic.ListView):
    """View listing all movies."""

    model = Movie

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['genres'] = Genre.objects.all().order_by('name')
        return context


class GenreMovieListView(generic.ListView):
    """Display movies belonging to a selected genre."""

    model = Movie
    template_name = 'catalog/movie_list.html'

    def get_queryset(self):
        return Movie.objects.filter(
            genre__id=self.kwargs['pk']
        ).distinct()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['selected_genre'] = get_object_or_404(
            Genre, pk=self.kwargs['pk']
        )
        context['genres'] = Genre.objects.all().order_by('name')
        return context


class MovieDetailView(generic.DetailView):
    """Display movie details and check rental availability."""

    model = Movie

    def post(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')

        self.object = self.get_object()
        rental_date = request.POST.get('rental_date')

        try:
            selected_date = datetime.date.fromisoformat(rental_date)
        except (ValueError, TypeError):
            messages.error(request, 'Please select a valid rental date.')
            return redirect(self.object.get_absolute_url())

        if selected_date < datetime.date.today():
            messages.error(request, 'Rental date cannot be in the past.')
            return redirect(self.object.get_absolute_url())

        booked_copy_ids = Booking.objects.filter(
            rental_date=selected_date
        ).values_list('movie_copy_id', flat=True)

        available_copies = MovieCopy.objects.filter(
            movie=self.object,
            status='a'
        ).exclude(
            id__in=booked_copy_ids
        )

        if available_copies.exists():
            messages.success(
                request,
                f'{self.object.title} is available for {selected_date}.'
            )
        else:
            messages.error(
                request,
                f'No copies of {self.object.title} are available for {selected_date}.'
            )

        return redirect(self.object.get_absolute_url())



class DirectorListView(LoginRequiredMixin, generic.ListView):
    """View listing all directors."""

    model = Director


class DirectorDetailView(LoginRequiredMixin, generic.DetailView):
    """View displaying details for a director."""

    model = Director


class RentedMoviesByUserListView(LoginRequiredMixin, generic.ListView):
    """View listing movies currently rented by the logged-in user."""

    model = MovieCopy
    template_name = 'catalog/my_movies.html'
    paginate_by = 10

    def get_queryset(self):
        return MovieCopy.objects.filter(
            renter=self.request.user
        ).filter(
            status__exact='r'
        ).order_by('due_back')


class DirectorCreate(CreateView):
    """View for creating a director."""

    model = Director

    fields = [
        'first_name',
        'last_name',
        'date_of_birth',
        'date_of_death',
        'director_image'
    ]

    def form_valid(self, form):
        post = form.save(commit=False)
        post.save()

        return HttpResponseRedirect(
            reverse('director_list')
        )


class DirectorUpdate(UpdateView):
    """View for updating a director."""

    model = Director

    fields = [
        'first_name',
        'last_name',
        'date_of_birth',
        'date_of_death',
        'director_image'
    ]

    def form_valid(self, form):
        post = form.save(commit=False)
        post.save()

        return HttpResponseRedirect(
            reverse('director_list')
        )


def director_delete(request, pk):
    """Delete a director if no movies reference the director."""

    director = get_object_or_404(
        Director,
        pk=pk
    )

    try:
        director.delete()

        messages.success(
            request,
            (
                director.first_name + ' ' +
                director.last_name +
                " has been deleted"
            )
        )

    except Exception:
        messages.success(
            request,
            (
                director.first_name + ' ' +
                director.last_name +
                ' cannot be deleted. Movies exist for this director'
            )
        )

    return redirect('director_list')


class AvailableMoviesListView(generic.ListView):
    """View listing all movie copies currently available for rental."""

    model = MovieCopy
    template_name = 'catalog/moviecopy_list_available.html'
    paginate_by = 10

    def get_queryset(self):
        return MovieCopy.objects.filter(
            status__exact='a'
        ).order_by('movie__title')


class MovieCreate(CreateView):
    """View for creating a movie."""

    model = Movie

    fields = [
        'title',
        'director',
        'summary',
        'release_year',
        'runtime',
        'genre',
        'movie_image'
    ]

    def form_valid(self, form):
        post = form.save(commit=False)
        post.save()

        # Add selected genres to the movie.
        for genre in form.cleaned_data['genre']:
            the_genre = get_object_or_404(
                Genre,
                name=genre
            )

            post.genre.add(the_genre)

        post.save()

        return HttpResponseRedirect(
            reverse('movie_list')
        )


class MovieUpdate(UpdateView):
    """View for updating a movie."""

    model = Movie

    fields = [
        'title',
        'director',
        'summary',
        'release_year',
        'runtime',
        'genre',
        'movie_image'
    ]

    def form_valid(self, form):
        post = form.save(commit=False)

        # Remove previously stored genres.
        for genre in post.genre.all():
            post.genre.remove(genre)

        # Add genres selected on the form.
        for genre in form.cleaned_data['genre']:
            the_genre = get_object_or_404(
                Genre,
                name=genre
            )

            post.genre.add(the_genre)

        post.save()

        return HttpResponseRedirect(
            reverse('movie_list')
        )


def movie_delete(request, pk):
    """Delete a movie if no physical copies reference the movie."""

    movie = get_object_or_404(
        Movie,
        pk=pk
    )

    try:
        movie.delete()

        messages.success(
            request,
            movie.title + " has been deleted"
        )

    except Exception:
        messages.success(
            request,
            (
                movie.title +
                " cannot be deleted. Movie copies exist for this movie"
            )
        )

    return redirect('movie_list')

