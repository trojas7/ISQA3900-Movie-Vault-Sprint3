
from django.urls import path
from . import views


urlpatterns = [
    # Home
    path('', views.index, name='index'),

    # Movies
    path(
        'movies/',
        views.MovieListView.as_view(),
        name='movie_list'
    ),
    path(
        'movie/<int:pk>/',
        views.MovieDetailView.as_view(),
        name='movie_detail'
    ),
    path(
        'movie/create/',
        views.MovieCreate.as_view(),
        name='movie_create'
    ),
    path(
        'movie/<int:pk>/update/',
        views.MovieUpdate.as_view(),
        name='movie_update'
    ),
    path(
        'movie/<int:pk>/delete/',
        views.movie_delete,
        name='movie_delete'
    ),

    # Browse movies by genre
    path(
        'genre/<int:pk>/',
        views.GenreMovieListView.as_view(),
        name='genre_movies'
    ),

    # Directors
    path(
        'directors/',
        views.DirectorListView.as_view(),
        name='director_list'
    ),
    path(
        'director/<int:pk>/',
        views.DirectorDetailView.as_view(),
        name='director_detail'
    ),
    path(
        'director/create/',
        views.DirectorCreate.as_view(),
        name='director_create'
    ),
    path(
        'director/<int:pk>/update/',
        views.DirectorUpdate.as_view(),
        name='director_update'
    ),
    path(
        'director/<int:pk>/delete/',
        views.director_delete,
        name='director_delete'
    ),

    # Rentals
    path(
        'my_movies/',
        views.RentedMoviesByUserListView.as_view(),
        name='my_movies'
    ),
    path(
        'available/',
        views.AvailableMoviesListView.as_view(),
        name='all_available'
    ),
]
