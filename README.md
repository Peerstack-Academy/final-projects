# 🎬 MovieVault — Movie Rental System

A full-stack movie rental platform with a Prime Video-inspired UI, built with Django REST Framework + React. Browse 800+ movies with posters, trailers, cast info, and ratings — all fetched from TMDB.

![Stack](https://img.shields.io/badge/Django-5-green) ![Stack](https://img.shields.io/badge/React-18-blue) ![Stack](https://img.shields.io/badge/Vite-5-purple)

## ✨ Features

- **800+ real movies** with posters, trailers, cast, and ratings from TMDB
- **Prime Video-style UI** — dark theme, hero banner, horizontal scrolling rows
- **Search** — find movies instantly by title
- **JWT Authentication** — register, login, Google OAuth support
- **Role-based access** — Admin, Staff, and Customer dashboards
- **Movie catalog** — browse by genre, rating, availability
- **Reservations & Rentals** — reserve, checkout, return flow
- **Reviews & Wishlist** — rate movies, save favorites
- **Responsive design** — works on desktop and mobile

## 🚀 Quick Start (Local — No Docker)

### 1. Clone the repo

```bash
git clone https://github.com/narminazizova18-tech/movie-rental-page-demo.git
cd movie-rental-page-demo
```

### 2. Setup environment

```bash
cp .env.example .env
```

Then edit `.env` and add your TMDB API key (free at https://www.themoviedb.org/settings/api):

```
TMDB_API_KEY=your_key_here
```

### 3. Backend setup

```bash
cd backend
pip install -r requirements.txt
python manage.py migrate --settings=config.settings.local_sqlite
python manage.py seed_data --settings=config.settings.local_sqlite
python manage.py runserver --settings=config.settings.local_sqlite
```

Backend runs at **http://localhost:8000**

### 4. Frontend setup (new terminal)

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at **http://localhost:5173**

### 5. (Optional) Load more movies from TMDB

```bash
cd backend
python manage.py fetch_tmdb_movies --settings=config.settings.local_sqlite --pages 10
```

This fetches hundreds of additional movies with posters and trailers.

## 🐳 Quick Start (Docker)

```bash
cp .env.example .env
# Edit .env and add your TMDB_API_KEY

docker compose up --build
docker compose exec backend python manage.py migrate
docker compose exec backend python manage.py seed_data
```

- Frontend: http://localhost:5173
- Backend API: http://localhost:8000/api/
- API Docs (Swagger): http://localhost:8000/api/docs/

## 🔑 Demo Accounts

| Role | Email | Password |
|------|-------|----------|
| Admin | admin@demo.com | AdminPass123! |
| Staff | staff@demo.com | StaffPass123! |
| Customer | customer@demo.com | CustPass123! |

## 🔒 Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `TMDB_API_KEY` | No | TMDB API key for movie data. Get free at https://www.themoviedb.org/settings/api |
| `SECRET_KEY` | Yes | Django secret key |
| `DEBUG` | No | `True` for development |
| `POSTGRES_*` | Docker only | PostgreSQL connection settings |
| `REDIS_URL` | Docker only | Redis URL |
| `STRIPE_SECRET_KEY` | No | Stripe payments (optional) |
| `PAYPAL_CLIENT_ID` | No | PayPal payments (optional) |

**Never commit your `.env` file!** It's in `.gitignore` by default.

## 📁 Project Structure

```
movie-rental-page-demo/
├── backend/
│   ├── apps/
│   │   ├── catalog/          # Movies, genres, ratings
│   │   ├── inventory/        # Movie copies, branches, pricing
│   │   ├── rentals/          # Rental transactions
│   │   ├── reservations/     # Movie holds
│   │   ├── payments/         # Stripe/PayPal integration
│   │   ├── reviews/          # Reviews & wishlist
│   │   ├── promotions/       # Discount codes & memberships
│   │   ├── auth_app/         # JWT authentication
│   │   ├── users/            # User model & management
│   │   ├── customers/        # Customer profiles
│   │   ├── staff/            # Staff profiles
│   │   └── shared/           # Base models, exceptions, permissions
│   ├── config/settings/      # base.py, local_sqlite.py, test.py
│   └── manage.py
├── frontend/
│   ├── src/
│   │   ├── pages/            # Home, Login, Register, MovieDetail
│   │   ├── components/       # Navbar, MovieCard, SearchBar, etc.
│   │   ├── services/         # API client modules
│   │   ├── context/          # Auth context
│   │   └── styles/           # Global CSS (Prime Video-inspired)
│   └── package.json
├── docs/
├── .env.example
├── docker-compose.yml
└── README.md
```

## 🧪 Running Tests

```bash
cd backend
python manage.py test --settings=config.settings.test
```

## 📡 API Endpoints

| Endpoint | Description |
|----------|-------------|
| `POST /api/auth/register/` | Create account |
| `POST /api/auth/login/` | Get JWT tokens |
| `GET /api/movies/` | List all movies |
| `GET /api/movies/{id}/` | Movie details + cast |
| `GET /api/genres/` | List genres |
| `POST /api/reservations/` | Reserve a movie |
| `POST /api/rentals/` | Start a rental |
| `GET /api/reviews/` | Movie reviews |
| `GET /api/docs/` | Swagger UI (all endpoints) |

## License

Not yet specified — add a `LICENSE` file appropriate for your use case before distributing.
