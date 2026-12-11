
from django.test import TestCase
from django.urls import reverse
from .models import Movie, Genre, Director


class MovieVaultTests(TestCase):

    def setUp(self):
        # Create a test genre
        self.genre = Genre.objects.create(
            name="Horror"
        )

        # Create a test director
        self.director = Director.objects.create(
            first_name="Stanley",
            last_name="Kubrick"
        )

        # Create a test movie
        self.movie = Movie.objects.create(
            title="The Shining",
            director=self.director,
            summary="A horror movie.",
            release_year=1980
        )

        # Assign the genre to the movie
        self.movie.genre.add(self.genre)

    # Test 1: Verify the movie catalog page
    def test_movie_list_page(self):
        response = self.client.get(
            reverse('movie_list')
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "The Shining")

    # Test 2: Verify the movie details page
    def test_movie_detail_page(self):
        response = self.client.get(
            reverse('movie_detail', args=[self.movie.pk])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "The Shining")
        self.assertContains(response, "Stanley")
        self.assertContains(response, "Kubrick")

    # Test 3: Verify the genre filter
    def test_genre_filter(self):
        response = self.client.get(
            reverse('genre_movies', args=[self.genre.pk])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "The Shining")
        self.assertContains(
            response,
            "Showing Horror Movies"
        )
