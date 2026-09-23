"""
Seeds realistic demo data (spec section 30): an admin, staff, customers,
genres, movies, movie copies, and rental prices. Safe to run repeatedly —
uses get_or_create throughout, and the application never depends on this
data existing (it's for local/demo convenience only).

When TMDB_API_KEY is set, also downloads movie posters and trailer URLs.
"""
import logging
import time
from datetime import date
from decimal import Decimal

import requests
from django.conf import settings
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.db import transaction

from apps.catalog.models import AgeRating, Genre, Movie, MovieFormat
from apps.customers.models import CustomerProfile
from apps.inventory.models import Branch, MovieCopy, RentalPrice
from apps.promotions.models import DiscountCode, MembershipPlan
from apps.staff.models import StaffProfile
from apps.users.models import User

logger = logging.getLogger("movie_rental")

GENRES = ["Action", "Comedy", "Drama", "Sci-Fi", "Horror", "Animation", "Adventure", "Thriller", "Romance", "Fantasy"]
AGE_RATINGS = [("G", 0, 0), ("PG", 0, 1), ("PG-13", 13, 2), ("R", 17, 3)]
FORMATS = ["DVD", "Blu-ray", "Digital"]

# (title, genre, age_rating, year, duration, rating, description, tmdb_search_query)
# tmdb_search_query is used to find the movie on TMDB for poster/trailer
MOVIES = [
    ("The Dark Knight", "Action", "PG-13", 2008, 152, 9.0, "When the menace known as the Joker wreaks havoc on Gotham, Batman must face one of the greatest psychological tests.", "The Dark Knight 2008"),
    ("Mad Max: Fury Road", "Action", "PG-13", 2015, 120, 8.1, "In a post-apocalyptic wasteland, a woman rebels against a tyrannical ruler with the help of a drifter.", "Mad Max Fury Road"),
    ("John Wick", "Action", "R", 2014, 101, 7.4, "An ex-hitman comes out of retirement to track down the gangsters who killed his dog.", "John Wick 2014"),
    ("Gladiator", "Action", "R", 2000, 155, 8.5, "A former Roman General sets out to exact vengeance against the emperor who murdered his family.", "Gladiator 2000"),
    ("The Grand Budapest Hotel", "Comedy", "R", 2014, 99, 8.1, "A concierge at a famous European hotel between the wars teams up with a lobby boy.", "The Grand Budapest Hotel"),
    ("Superbad", "Comedy", "R", 2007, 113, 7.6, "Two co-dependent high school seniors are forced to deal with separation anxiety after their plan to stage a party goes awry.", "Superbad"),
    ("The Hangover", "Comedy", "R", 2009, 100, 7.7, "Three buddies wake up from a bachelor party in Las Vegas with no memory and the bachelor missing.", "The Hangover"),
    ("The Shawshank Redemption", "Drama", "R", 1994, 142, 9.3, "Two imprisoned men bond over a number of years, finding solace and eventual redemption through acts of common decency.", "The Shawshank Redemption"),
    ("Forrest Gump", "Drama", "PG-13", 1994, 142, 8.8, "The presidencies of Kennedy and Johnson, the Vietnam War, and other historical events unfold from the perspective of an Alabama man.", "Forrest Gump"),
    ("The Godfather", "Drama", "R", 1972, 175, 9.2, "The aging patriarch of an organized crime dynasty transfers control of his empire to his reluctant son.", "The Godfather"),
    ("Inception", "Drama", "PG-13", 2010, 148, 8.8, "A thief who steals corporate secrets through dream-sharing technology is given the inverse task of planting an idea.", "Inception"),
    ("Interstellar", "Sci-Fi", "PG-13", 2014, 169, 8.6, "A team of explorers travel through a wormhole in space in an attempt to ensure humanity's survival.", "Interstellar"),
    ("The Matrix", "Sci-Fi", "R", 1999, 136, 8.7, "A computer programmer discovers that reality as he knows it is a simulation created by machines.", "The Matrix"),
    ("Blade Runner 2049", "Sci-Fi", "R", 2017, 164, 8.0, "Young Blade Runner K's discovery of a long-buried secret leads him to find a former Blade Runner.", "Blade Runner 2049"),
    ("Dune", "Sci-Fi", "PG-13", 2021, 155, 8.0, "Paul Atreides must travel to the most dangerous planet in the universe to ensure the future of his family.", "Dune 2021"),
    ("The Conjuring", "Horror", "R", 2013, 112, 7.5, "Paranormal investigators work to help a family terrorized by a dark presence in their farmhouse.", "The Conjuring"),
    ("Get Out", "Horror", "R", 2017, 104, 7.7, "A young African-American visits his white girlfriend's parents for the weekend, where his uneasiness turns to terror.", "Get Out"),
    ("A Quiet Place", "Horror", "PG-13", 2018, 90, 7.5, "In a post-apocalyptic world, a family is forced to live in silence while hiding from monsters.", "A Quiet Place"),
    ("Spirited Away", "Animation", "PG", 2001, 125, 8.6, "During her family's move to the suburbs, a sullen 10-year-old girl wanders into a world ruled by gods and witches.", "Spirited Away"),
    ("Coco", "Animation", "PG", 2017, 105, 8.4, "Aspiring musician Miguel enters the Land of the Dead to find his great-great-grandfather.", "Coco 2017"),
    ("Finding Nemo", "Animation", "G", 2003, 100, 8.2, "A clownfish father must cross the ocean to find his abducted son Nemo.", "Finding Nemo"),
    ("Up", "Animation", "PG", 2009, 96, 8.3, "An elderly widower and an earnest boy scout embark on a journey to South America in a house lifted by balloons.", "Up 2009"),
    ("Pirates of the Caribbean", "Adventure", "PG-13", 2003, 143, 8.1, "A blacksmith joins forces with a pirate in order to rescue his kidnapped fiancee.", "Pirates of the Caribbean The Curse of the Black Pearl"),
    ("The Lord of the Rings", "Adventure", "PG-13", 2001, 178, 8.8, "A hobbit and eight companions set out on a journey to destroy the powerful One Ring.", "The Lord of the Rings The Fellowship of the Ring"),
    ("Se7en", "Thriller", "R", 1995, 127, 8.6, "Two detectives hunt a serial killer who uses the seven deadly sins as his motives.", "Se7en"),
    ("Gone Girl", "Thriller", "R", 2014, 149, 8.1, "With his wife's disappearance having become the focus of intense media coverage, a man's world begins to crumble.", "Gone Girl"),
    ("The Notebook", "Romance", "PG-13", 2004, 123, 7.8, "A poor yet passionate young man falls in love with a rich young woman, giving her a sense of freedom.", "The Notebook"),
    ("La La Land", "Romance", "PG-13", 2016, 128, 8.0, "While navigating their careers in Los Angeles, a pianist and an actress fall in love.", "La La Land"),
    ("Harry Potter and the Sorcerer's Stone", "Fantasy", "PG", 2001, 152, 8.1, "An orphaned boy discovers he's a wizard and attends a magical school.", "Harry Potter and the Philosophers Stone"),
    ("The Lord of the Rings: Return of the King", "Fantasy", "PG-13", 2003, 201, 9.0, "Gandalf and Aragorn lead the World of Men against Sauron's army to draw his gaze from Frodo and Sam.", "The Lord of the Rings The Return of the King"),
]

TMDB_BASE_URL = "https://api.themoviedb.org/3"
TMDB_IMAGE_BASE_URL = "https://image.tmdb.org/t/p/w500"


class Command(BaseCommand):
    help = "Seed realistic demo data: admin, staff, customers, genres, movies, copies, and prices. Downloads posters from TMDB if API key is set."

    @transaction.atomic
    def handle(self, *args, **options):
        admin, created = User.objects.get_or_create(
            email="admin@demo.com", defaults={"role": User.Role.ADMIN, "is_staff": True, "is_superuser": True}
        )
        if created:
            admin.set_password("AdminPass123!")
            admin.save()
        self.stdout.write(self.style.SUCCESS(f"Admin: admin@demo.com / AdminPass123! ({'created' if created else 'exists'})"))

        branch, _ = Branch.objects.get_or_create(
            code="DTN-01",
            defaults={"name": "Downtown Branch", "address_line": "1 Main St", "city": "Baku", "country": "Azerbaijan"},
        )

        staff_user, created = User.objects.get_or_create(email="staff@demo.com", defaults={"role": User.Role.STAFF})
        if created:
            staff_user.set_password("StaffPass123!")
            staff_user.save()
            StaffProfile.objects.create(
                user=staff_user, first_name="Sam", last_name="Staffer", date_of_birth=date(1990, 1, 1), branch=branch
            )
        self.stdout.write(self.style.SUCCESS(f"Staff: staff@demo.com / StaffPass123! ({'created' if created else 'exists'})"))

        customer_user, created = User.objects.get_or_create(email="customer@demo.com", defaults={"role": User.Role.CUSTOMER})
        if created:
            customer_user.set_password("CustPass123!")
            customer_user.save()
            CustomerProfile.objects.create(
                user=customer_user, first_name="Cathy", last_name="Customer", date_of_birth=date(1995, 6, 15)
            )
        self.stdout.write(self.style.SUCCESS(f"Customer: customer@demo.com / CustPass123! ({'created' if created else 'exists'})"))

        genres = {name: Genre.objects.get_or_create(name=name)[0] for name in GENRES}
        age_ratings = {
            name: AgeRating.objects.get_or_create(name=name, defaults={"minimum_age": age, "sort_order": order})[0]
            for name, age, order in AGE_RATINGS
        }
        formats = {name: MovieFormat.objects.get_or_create(name=name)[0] for name in FORMATS}

        # TMDB API session for fetching posters and trailers
        tmdb_api_key = getattr(settings, "TMDB_API_KEY", "") or ""
        session = requests.Session() if tmdb_api_key else None
        if session:
            session.params = {"api_key": tmdb_api_key}
            self.stdout.write(self.style.SUCCESS("TMDB API key found — will download posters and trailers."))
        else:
            self.stdout.write(self.style.WARNING("No TMDB_API_KEY set — movies will be created without posters/trailers."))

        created_count = 0
        for title, genre_name, rating_name, year, duration, rating, description, tmdb_query in MOVIES:
            movie, movie_created = Movie.objects.get_or_create(
                title=title,
                defaults={
                    "release_year": year,
                    "duration_minutes": duration,
                    "rating": Decimal(str(rating)),
                    "description": description,
                    "status": Movie.Status.PUBLISHED,
                    "genre": genres[genre_name],
                    "age_rating": age_ratings[rating_name],
                },
            )
            if movie_created:
                created_count += 1

            # Fetch poster from TMDB if movie has no poster yet
            if session and not movie.poster:
                try:
                    search_resp = session.get(f"{TMDB_BASE_URL}/search/movie", params={"query": tmdb_query, "year": year}, timeout=15)
                    search_resp.raise_for_status()
                    results = search_resp.json().get("results", [])
                    if results:
                        tmdb_movie = results[0]
                        poster_path = tmdb_movie.get("poster_path")
                        if poster_path:
                            image_resp = session.get(f"{TMDB_IMAGE_BASE_URL}{poster_path}", timeout=15)
                            image_resp.raise_for_status()
                            movie.poster.save(f"{movie.id}.jpg", ContentFile(image_resp.content), save=True)
                            self.stdout.write(f"  🖼️  Downloaded poster for: {movie.title}")

                        # Fetch trailer URL
                        if not movie.trailer_url:
                            videos_resp = session.get(f"{TMDB_BASE_URL}/movie/{tmdb_movie['id']}/videos", timeout=15)
                            videos_resp.raise_for_status()
                            videos = videos_resp.json().get("results", [])
                            youtube_videos = [v for v in videos if v.get("site") == "YouTube"]
                            trailer = next((v for v in youtube_videos if v.get("type") == "Trailer"), None) or (youtube_videos[0] if youtube_videos else None)
                            if trailer:
                                movie.trailer_url = f"https://www.youtube.com/watch?v={trailer['key']}"
                                movie.save(update_fields=["trailer_url"])
                                self.stdout.write(f"  🎥 Found trailer for: {movie.title}")

                        time.sleep(0.1)  # Rate limit
                except Exception as exc:
                    logger.warning("Could not fetch TMDB data for '%s': %s", title, exc)

            fmt = formats["DVD"]
            if not MovieCopy.objects.filter(movie=movie, format=fmt, branch=branch).exists():
                MovieCopy.objects.create(
                    movie=movie, format=fmt, branch=branch,
                    copy_type=MovieCopy.CopyType.PHYSICAL_COPY, copy_role=MovieCopy.CopyRole.BRANCH_COPY,
                )
            if not RentalPrice.objects.filter(movie=movie, format=fmt, is_current=True).exists():
                RentalPrice.objects.create(
                    movie=movie, format=fmt, rental_price=Decimal("3.99"), deposit_amount=Decimal("1.00"),
                    daily_late_fee=Decimal("0.50"), rental_duration_days=7,
                )

        MembershipPlan.objects.get_or_create(
            name="Gold Membership",
            defaults={
                "description": "10% off every rental, no monthly rental limit.",
                "monthly_price": Decimal("9.99"),
                "rental_discount_percent": Decimal("10.00"),
            },
        )
        DiscountCode.objects.get_or_create(
            code="WELCOME10",
            defaults={
                "description": "10% off your first checkout.",
                "discount_type": DiscountCode.DiscountType.PERCENTAGE,
                "discount_value": Decimal("10.00"),
            },
        )

        self.stdout.write(self.style.SUCCESS(f"\nCreated {created_count} new movies (total {len(MOVIES)} in seed list)."))
        self.stdout.write(self.style.SUCCESS(f"All movies have copies and pricing at {branch.name}."))
        self.stdout.write(self.style.SUCCESS("Seeded 'Gold Membership' plan and 'WELCOME10' discount code."))
