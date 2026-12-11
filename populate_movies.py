import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'movievault.settings')
django.setup()


from catalog.models import Movie, MovieCopy, Director, Genre
from django.db import transaction

# Movie information and inventory
movies_data = [
    {
        "title": "Jurassic Park",
        "year": 1993,
        "director": ("Steven", "Spielberg"),
        "genres": ["Adventure", "Sci-Fi"],
        "runtime": 127,
        "summary": "A theme park featuring cloned dinosaurs becomes dangerous when its security systems fail.",
        "format": "Blu-ray",
        "copies": 2,
    },
    {
        "title": "The Dark Knight",
        "year": 2008,
        "director": ("Christopher", "Nolan"),
        "genres": ["Action", "Crime"],
        "runtime": 152,
        "summary": "Batman faces the Joker, a criminal mastermind who brings chaos to Gotham City.",
        "format": "4K UHD",
        "copies": 2,
    },
    {
        "title": "The Matrix",
        "year": 1999,
        "director": ("Lana", "Wachowski"),
        "genres": ["Sci-Fi", "Action"],
        "runtime": 136,
        "summary": "A computer hacker discovers that the world he knows is a simulated reality.",
        "format": "DVD",
        "copies": 1,
    },
    {
        "title": "Halloween",
        "year": 1978,
        "director": ("John", "Carpenter"),
        "genres": ["Horror", "Thriller"],
        "runtime": 91,
        "summary": "A masked killer returns to his hometown on Halloween night.",
        "format": "Blu-ray",
        "copies": 1,
    },
    {
        "title": "Inception",
        "year": 2010,
        "director": ("Christopher", "Nolan"),
        "genres": ["Sci-Fi", "Action"],
        "runtime": 148,
        "summary": "A skilled thief enters people's dreams to steal secrets and plant an idea.",
        "format": "Blu-ray",
        "copies": 1,
    },
]

with transaction.atomic():
    for data in movies_data:

        # Create or retrieve director
        director, _ = Director.objects.get_or_create(
            first_name=data["director"][0],
            last_name=data["director"][1]
        )

        # Create or retrieve movie
        movie, created = Movie.objects.get_or_create(
            title=data["title"],
            release_year=data["year"],
            defaults={
                "director": director,
                "summary": data["summary"],
                "runtime": data["runtime"],
            }
        )

        # Add genres
        for genre_name in data["genres"]:
            genre, _ = Genre.objects.get_or_create(
                name=genre_name
            )
            movie.genre.add(genre)

        # Add missing physical copies
        existing_copies = MovieCopy.objects.filter(
            movie=movie,
            format=data["format"]
        ).count()

        copies_needed = max(
            0,
            data["copies"] - existing_copies
        )

        for _ in range(copies_needed):
            MovieCopy.objects.create(
                movie=movie,
                format=data["format"],
                status="a"
            )

        print(
            f"{movie.title}: "
            f"{copies_needed} new copies added"
        )

print("Movie Vault test inventory import complete!")
