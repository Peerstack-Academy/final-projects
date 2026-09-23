"""
Shared test fixtures/factories used across every app's test suite (Phase
12). Centralizing this setup means each test file focuses on what it's
actually testing instead of re-deriving "how do I make a rentable movie".
"""
from datetime import date
from decimal import Decimal

from apps.catalog.models import AgeRating, Genre, Movie, MovieFormat
from apps.customers.models import CustomerProfile
from apps.inventory.models import Branch, MovieCopy, RentalPrice
from apps.staff.models import StaffProfile
from apps.users.models import User


def create_admin(email="admin@test.com", password="AdminPass123!"):
    return User.objects.create_superuser(email=email, password=password)


def create_customer(email="customer@test.com", password="CustPass123!", **overrides):
    user = User.objects.create_user(email=email, password=password, role=User.Role.CUSTOMER)
    defaults = {
        "user": user,
        "first_name": "Test",
        "last_name": "Customer",
        "date_of_birth": date(1995, 1, 1),
    }
    defaults.update(overrides)
    profile = CustomerProfile.objects.create(**defaults)
    return user, profile


def create_staff(email="staff@test.com", branch=None, password="StaffPass123!", **overrides):
    user = User.objects.create_user(email=email, password=password, role=User.Role.STAFF)
    branch = branch or create_branch()
    defaults = {
        "user": user,
        "first_name": "Test",
        "last_name": "Staff",
        "date_of_birth": date(1988, 1, 1),
        "branch": branch,
    }
    defaults.update(overrides)
    profile = StaffProfile.objects.create(**defaults)
    return user, profile


def create_branch(name=None, code=None, **overrides):
    name = name or f"Branch-{Branch.objects.count() + 1}"
    defaults = {
        "name": name,
        "code": code or f"{name[:3].upper()}-{Branch.objects.count() + 1:03d}",
        "address_line": "1 Test St",
        "city": "Baku",
        "country": "Azerbaijan",
    }
    defaults.update(overrides)
    return Branch.objects.create(**defaults)


def create_genre(name=None):
    name = name or f"Genre-{Genre.objects.count() + 1}"
    return Genre.objects.create(name=name)


def create_age_rating(name=None, minimum_age=13, sort_order=3):
    name = name or f"Rating-{AgeRating.objects.count() + 1}"
    return AgeRating.objects.create(name=name, minimum_age=minimum_age, sort_order=sort_order)


def create_format(name=None):
    name = name or f"Format-{MovieFormat.objects.count() + 1}"
    return MovieFormat.objects.create(name=name)


def create_movie(genre=None, age_rating=None, status=Movie.Status.PUBLISHED, **overrides):
    defaults = {
        "title": "Test Movie",
        "release_year": 2023,
        "duration_minutes": 100,
        "status": status,
        "genre": genre or create_genre(),
        "age_rating": age_rating or create_age_rating(),
    }
    defaults.update(overrides)
    return Movie.objects.create(**defaults)


def create_movie_copy(movie=None, fmt=None, branch=None, **overrides):
    defaults = {
        "movie": movie or create_movie(),
        "format": fmt or create_format(),
        "branch": branch if branch is not None else create_branch(),
        "copy_type": MovieCopy.CopyType.PHYSICAL_COPY,
        "copy_role": MovieCopy.CopyRole.BRANCH_COPY,
    }
    defaults.update(overrides)
    return MovieCopy.objects.create(**defaults)


def create_rental_price(movie, fmt, rental_price="4.99", deposit="1.00", late_fee="0.50", duration_days=7):
    return RentalPrice.objects.create(
        movie=movie,
        format=fmt,
        rental_price=Decimal(rental_price),
        deposit_amount=Decimal(deposit),
        daily_late_fee=Decimal(late_fee),
        rental_duration_days=duration_days,
    )


def create_rentable_movie(**kwargs):
    """One-call setup for the common case: a published movie with one available,
    priced copy at a branch. Returns (movie, copy, branch, fmt)."""
    branch = kwargs.pop("branch", None) or create_branch()
    fmt = kwargs.pop("fmt", None) or create_format()
    movie = kwargs.pop("movie", None) or create_movie(**kwargs)
    copy = create_movie_copy(movie=movie, fmt=fmt, branch=branch)
    create_rental_price(movie, fmt)
    return movie, copy, branch, fmt
