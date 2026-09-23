"""
Populates the catalog with real movie data from TMDB (The Movie Database)
-- https://www.themoviedb.org/. Requires a free TMDB API key (v3 auth) set
as TMDB_API_KEY in .env (see https://www.themoviedb.org/settings/api).

This product uses the TMDB API but is not endorsed or certified by TMDB.
"""
import logging
import time
from decimal import Decimal

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.catalog.models import AgeRating, Genre, Movie, MovieCastMember, MovieFormat
from apps.inventory.models import Branch, MovieCopy, RentalPrice

logger = logging.getLogger("movie_rental")

TMDB_BASE_URL = "https://api.themoviedb.org/3"
TMDB_IMAGE_BASE_URL = "https://image.tmdb.org/t/p/w500"
TMDB_PROFILE_IMAGE_BASE_URL = "https://image.tmdb.org/t/p/w185"
US_CERTIFICATIONS = {"G": 0, "PG": 1, "PG-13": 13, "R": 17, "NC-17": 18}
MAX_CAST_MEMBERS = 8


class Command(BaseCommand):
    help = "Fetch real movies (title, poster, trailer, cast, description, genre) from TMDB into the catalog."

    def add_arguments(self, parser):
        parser.add_argument("--pages", type=int, default=5, help="Number of TMDB result pages to fetch (20 movies/page). TMDB allows up to 500.")
        parser.add_argument("--category", default="popular", choices=["popular", "top_rated", "now_playing", "upcoming"], help="Which TMDB movie list to pull from.")
        parser.add_argument("--branch-code", default="DTN-01", help="Branch code to stock copies at.")
        parser.add_argument("--with-certifications", action="store_true", help="Fetch accurate US age ratings per movie (slower).")

    def handle(self, *args, **options):
        import requests

        api_key = getattr(settings, "TMDB_API_KEY", "") or ""
        if not api_key:
            raise CommandError("TMDB_API_KEY is not set. Get a free key at https://www.themoviedb.org/settings/api and add it to your .env file.")

        session = requests.Session()
        session.params = {"api_key": api_key}

        branch, _ = Branch.objects.get_or_create(
            code=options["branch_code"],
            defaults={"name": "Downtown Branch", "address_line": "1 Main St", "city": "Baku", "country": "Azerbaijan"},
        )
        fmt, _ = MovieFormat.objects.get_or_create(name="Digital")
        not_rated, _ = AgeRating.objects.get_or_create(
            name="NR", defaults={"minimum_age": 0, "sort_order": 99, "description": "Not rated / unknown"}
        )

        genre_response = session.get(f"{TMDB_BASE_URL}/genre/movie/list", timeout=15)
        genre_response.raise_for_status()
        tmdb_genres = {g["id"]: g["name"] for g in genre_response.json()["genres"]}
        local_genres = {tid: Genre.objects.get_or_create(name=name)[0] for tid, name in tmdb_genres.items()}

        created_count = 0
        skipped_count = 0
        failed_pages = 0

        for page in range(1, options["pages"] + 1):
            try:
                list_response = session.get(f"{TMDB_BASE_URL}/movie/{options['category']}", params={"page": page}, timeout=15)
                list_response.raise_for_status()
                results = list_response.json().get("results", [])
            except Exception as exc:
                logger.warning("Could not fetch page %s: %s", page, exc)
                failed_pages += 1
                continue

            if not results:
                self.stdout.write(f"  (page {page} was empty)")
                break

            for entry in results:
                title = entry.get("title") or entry.get("original_title")
                if not title or Movie.objects.filter(title=title).exists():
                    skipped_count += 1
                    continue

                tmdb_id = entry["id"]
                genre_ids = entry.get("genre_ids") or []
                genre = local_genres.get(genre_ids[0]) if genre_ids else None
                if genre is None:
                    genre, _ = Genre.objects.get_or_create(name="Uncategorized")

                duration_minutes = 100
                age_rating = not_rated
                try:
                    detail = session.get(f"{TMDB_BASE_URL}/movie/{tmdb_id}", timeout=15).json()
                    duration_minutes = detail.get("runtime") or 100
                except Exception as exc:
                    logger.warning("Could not fetch runtime for '%s': %s", title, exc)

                if options["with_certifications"]:
                    try:
                        cert_response = session.get(f"{TMDB_BASE_URL}/movie/{tmdb_id}/release_dates", timeout=15).json()
                        for country in cert_response.get("results", []):
                            if country.get("iso_3166_1") == "US":
                                for release in country.get("release_dates", []):
                                    cert = release.get("certification")
                                    if cert in US_CERTIFICATIONS:
                                        age_rating, _ = AgeRating.objects.get_or_create(
                                            name=cert, defaults={"minimum_age": US_CERTIFICATIONS[cert], "sort_order": US_CERTIFICATIONS[cert]}
                                        )
                                        break
                    except Exception as exc:
                        logger.warning("Could not fetch certification for '%s': %s", title, exc)

                trailer_url = ""
                try:
                    videos = session.get(f"{TMDB_BASE_URL}/movie/{tmdb_id}/videos", timeout=15).json().get("results", [])
                    youtube_videos = [v for v in videos if v.get("site") == "YouTube"]
                    trailer = next((v for v in youtube_videos if v.get("type") == "Trailer"), None) or (youtube_videos[0] if youtube_videos else None)
                    if trailer:
                        trailer_url = f"https://www.youtube.com/watch?v={trailer['key']}"
                except Exception as exc:
                    logger.warning("Could not fetch trailer for '%s': %s", title, exc)

                cast_entries = []
                try:
                    credits = session.get(f"{TMDB_BASE_URL}/movie/{tmdb_id}/credits", timeout=15).json()
                    cast_entries = (credits.get("cast") or [])[:MAX_CAST_MEMBERS]
                except Exception as exc:
                    logger.warning("Could not fetch cast for '%s': %s", title, exc)

                release_year = 2000
                if entry.get("release_date"):
                    try:
                        release_year = int(entry["release_date"][:4])
                    except ValueError:
                        pass

                try:
                    with transaction.atomic():
                        movie = Movie.objects.create(
                            title=title, description=entry.get("overview", ""), release_year=release_year,
                            rating=Decimal(str(round(entry.get("vote_average", 0) or 0, 1))),
                            duration_minutes=duration_minutes, status=Movie.Status.PUBLISHED,
                            genre=genre, age_rating=age_rating, trailer_url=trailer_url,
                        )

                        poster_path = entry.get("poster_path")
                        if poster_path:
                            try:
                                image_response = session.get(f"{TMDB_IMAGE_BASE_URL}{poster_path}", timeout=15)
                                image_response.raise_for_status()
                                movie.poster.save(f"{movie.id}.jpg", ContentFile(image_response.content), save=True)
                            except Exception as exc:
                                logger.warning("Could not download poster for '%s': %s", title, exc)

                        for order, cast_member in enumerate(cast_entries):
                            profile_path = cast_member.get("profile_path")
                            photo_url = f"{TMDB_PROFILE_IMAGE_BASE_URL}{profile_path}" if profile_path else ""
                            MovieCastMember.objects.create(
                                movie=movie, actor_name=cast_member.get("name", "Unknown"),
                                character_name=cast_member.get("character", ""), photo_url=photo_url, billing_order=order,
                            )

                        for _ in range(2):
                            MovieCopy.objects.create(
                                movie=movie, format=fmt, branch=branch,
                                copy_type=MovieCopy.CopyType.PHYSICAL_COPY, copy_role=MovieCopy.CopyRole.BRANCH_COPY,
                            )
                        RentalPrice.objects.create(
                            movie=movie, format=fmt, rental_price=Decimal("3.99"), deposit_amount=Decimal("1.00"),
                            daily_late_fee=Decimal("0.50"), rental_duration_days=7,
                        )
                    created_count += 1
                    self.stdout.write(f"  + {title} ({release_year}) -- {len(cast_entries)} cast, trailer={'yes' if trailer_url else 'no'}")
                except Exception as exc:
                    logger.warning("Failed to save '%s': %s", title, exc)

                time.sleep(0.05)

            self.stdout.write(f"-- page {page}/{options['pages']} done ({created_count} created so far) --")

        self.stdout.write(self.style.SUCCESS(
            f"\nDone. Created {created_count} new movies, skipped {skipped_count} duplicates" + (f", {failed_pages} page(s) failed" if failed_pages else "") + "."
        ))
