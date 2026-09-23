import { useEffect, useState, useRef } from "react";
import { useSearchParams } from "react-router-dom";

import ErrorMessage from "../components/ErrorMessage";
import MovieGridSkeleton from "../components/MovieGridSkeleton";
import { catalogService } from "../services/catalogService";

export default function Home() {
  const [searchParams, setSearchParams] = useSearchParams();
  const category = searchParams.get("category") || "";
  
  const [movies, setMovies] = useState([]);
  const [searchQuery, setSearchQuery] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [featured, setFeatured] = useState(null);

  useEffect(() => {
    setLoading(true);
    setError(null);

    const fetchAllPages = async () => {
      try {
        const allMovies = [];
        for (let page = 1; page <= 10; page++) {
          const params = { page };
          if (searchQuery) params.search = searchQuery;
          const data = await catalogService.listMovies(params);
          const movies = data.results || [];
          allMovies.push(...movies);
          if (!data.next) break;
        }

        // Filter out inappropriate content
        const filtered = allMovies.filter((movie) => {
          const ageRating = (movie.age_rating?.name || "").toUpperCase();
          const title = (movie.title || "").toLowerCase();
          const desc = (movie.description || "").toLowerCase();
          const combined = title + ' ' + desc;
          if (ageRating === "NC-17" || ageRating === "X") return false;
          const adultKeywords = [
            "xxx", "sex", "erotic", "naked", "nude", "adult film", "porn", 
            "hardcore", "explicit", "fifty shades", "indecent", "blue film",
            "hot nights", "calde notti", "nikkatsu", "siping", "graphic desires",
            "hotel desire", "soulm8te", "virgin", "malena", "hot neighbors",
            "cheating wife", "serbian film", "girl next door", "white coat",
            "hot chick", "poppea", "helena", "erotic films", "impulse pictures",
            "adult", "sexual", "seduction", "lust", "pleasure"
          ];
          if (adultKeywords.some((kw) => combined.includes(kw))) return false;
          return true;
        });

        setMovies(filtered);
        if (filtered.length > 0 && !searchQuery) {
          setFeatured(filtered[Math.floor(Math.random() * Math.min(10, filtered.length))]);
        }
      } catch (err) {
        setError(err);
      } finally {
        setLoading(false);
      }
    };

    const timer = setTimeout(fetchAllPages, searchQuery ? 400 : 0);
    return () => clearTimeout(timer);
  }, [searchQuery]);

  const moviesByGenre = {};
  movies.forEach((movie) => {
    const genreName = movie.genre || "Other";
    if (!moviesByGenre[genreName]) moviesByGenre[genreName] = [];
    moviesByGenre[genreName].push(movie);
  });

  const MovieRow = ({ movieList, maxItems = 20 }) => {
    const rowRef = useRef(null);

    const scroll = (direction) => {
      if (!rowRef.current) return;
      const scrollAmount = rowRef.current.offsetWidth * 0.75;
      rowRef.current.scrollBy({
        left: direction === "left" ? -scrollAmount : scrollAmount,
        behavior: "smooth",
      });
    };

    return (
      <div className="movie-row-wrapper">
        <button className="scroll-btn scroll-btn-left" onClick={() => scroll("left")} aria-label="Scroll left">
          ‹
        </button>
        <div className="movie-row" ref={rowRef}>
          {movieList.slice(0, maxItems).map((movie) => (
            <a key={movie.id} href={`/movies/${movie.id}`} className="movie-row-card">
              <div className="movie-row-poster">
                {movie.poster ? (
                  <img src={movie.poster} alt={movie.title} loading="lazy" />
                ) : (
                  <div className="movie-row-placeholder">{movie.title[0]}</div>
                )}
                <div className="movie-row-overlay">
                  <span className="play-icon">▶</span>
                </div>
              </div>
              <div className="movie-row-info">
                <h3>{movie.title}</h3>
                <p>{movie.release_year} · ★ {movie.rating}</p>
              </div>
            </a>
          ))}
        </div>
        <button className="scroll-btn scroll-btn-right" onClick={() => scroll("right")} aria-label="Scroll right">
          ›
        </button>
      </div>
    );
  };

  return (
    <div className="home-page">
      {/* Hero Banner */}
      {featured && !loading && !searchQuery && (
        <div className="hero-banner">
          <div className="hero-poster">
            <img src={featured.poster || "/placeholder-poster.jpg"} alt={featured.title} />
          </div>
          <div className="hero-content">
            <h1 className="hero-title">{featured.title}</h1>
            <div className="hero-meta">
              <span className="hero-rating">★ {featured.rating}</span>
              <span className="hero-year">{featured.release_year}</span>
              <span className="hero-genre">{featured.genre}</span>
            </div>
            <p className="hero-description">{featured.description || "A popular movie now streaming."}</p>
            <div className="hero-actions">
              <a href={`/movies/${featured.id}`} className="btn btn-hero">
                ▶ Watch Now
              </a>
              <a href={`/movies/${featured.id}`} className="btn btn-hero-secondary">
                More Info
              </a>
            </div>
          </div>
        </div>
      )}

      {/* Search Bar */}
      <div className="home-search-wrapper">
        <div className="home-search">
          <span className="home-search-icon">🔍</span>
          <input
            type="text"
            className="home-search-input"
            placeholder="Search movies by title..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
          />
          {searchQuery && (
            <button className="home-search-clear" onClick={() => setSearchQuery("")}>✕</button>
          )}
        </div>
      </div>

      <ErrorMessage error={error} />

      {loading ? (
        <div className="section">
          <MovieGridSkeleton />
        </div>
      ) : searchQuery ? (
        /* Search Results */
        <section className="movie-section">
          <h2 className="section-title">
            Search results for "{searchQuery}" ({movies.length} found)
          </h2>
          {movies.length === 0 ? (
            <p className="empty-state">No movies found matching "{searchQuery}"</p>
          ) : (
            <MovieRow movieList={movies} maxItems={movies.length} />
          )}
        </section>
      ) : (
        <>
          {/* Popular Section */}
          <section id="popular" className="movie-section">
            <h2 className="section-title">🔥 Popular Movies</h2>
            <MovieRow movieList={movies.slice(0, 20)} maxItems={20} />
          </section>

          {/* Top Rated Row */}
          <section id="top-rated" className="movie-section">
            <h2 className="section-title">⭐ Top Rated</h2>
            <MovieRow
              movieList={[...movies].sort((a, b) => (b.rating || 0) - (a.rating || 0))}
              maxItems={20}
            />
          </section>

          {/* New Releases */}
          <section id="new-releases" className="movie-section">
            <h2 className="section-title">🆕 New Releases</h2>
            <MovieRow
              movieList={[...movies].sort((a, b) => (b.release_year || 0) - (a.release_year || 0))}
              maxItems={20}
            />
          </section>

          {/* Genre Rows */}
          {Object.entries(moviesByGenre)
            .filter(([, genreMovies]) => genreMovies.length >= 3)
            .sort((a, b) => b[1].length - a[1].length)
            .slice(0, 8)
            .map(([genre, genreMovies]) => (
              <section key={genre} className="movie-section">
                <h2 className="section-title">{genre}</h2>
                <MovieRow movieList={genreMovies} maxItems={15} />
              </section>
            ))}
        </>
      )}
    </div>
  );
}
