import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";

import ErrorMessage from "../components/ErrorMessage";
import LoadingSpinner from "../components/LoadingSpinner";
import StatusBadge from "../components/StatusBadge";
import { useAuth } from "../context/AuthContext";
import { catalogService } from "../services/catalogService";
import { reservationService } from "../services/reservationService";
import { reviewService } from "../services/reviewService";
import { wishlistService } from "../services/wishlistService";

function toEmbedUrl(trailerUrl) {
  if (!trailerUrl) return null;
  const match = trailerUrl.match(/[?&]v=([^&]+)/) || trailerUrl.match(/youtu\.be\/([^?]+)/);
  if (!match) return null;
  return `https://www.youtube.com/embed/${match[1]}`;
}

export default function MovieDetail() {
  const { id } = useParams();
  const { user } = useAuth();
  const navigate = useNavigate();

  const [movie, setMovie] = useState(null);
  const [reviews, setReviews] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [actionError, setActionError] = useState(null);
  const [actionMessage, setActionMessage] = useState(null);
  const [reviewForm, setReviewForm] = useState({ rating: 8, comment: "" });

  const loadReviews = () => reviewService.list({ movie: id }).then((data) => setReviews(data.results || []));

  useEffect(() => {
    setLoading(true);
    Promise.all([catalogService.getMovie(id), reviewService.list({ movie: id })])
      .then(([movieData, reviewData]) => {
        setMovie(movieData);
        setReviews(reviewData.results || []);
      })
      .catch(setError)
      .finally(() => setLoading(false));
  }, [id]);

  const handleReserve = async () => {
    setActionError(null);
    setActionMessage(null);
    try {
      await reservationService.create({ movie: id });
      setActionMessage("Reserved! Check My Reservations to complete checkout before it expires.");
    } catch (err) {
      setActionError(err);
    }
  };

  const handleWishlist = async () => {
    setActionError(null);
    setActionMessage(null);
    try {
      await wishlistService.add(id);
      setActionMessage("Added to your wishlist.");
    } catch (err) {
      setActionError(err);
    }
  };

  const handleReviewSubmit = async (e) => {
    e.preventDefault();
    setActionError(null);
    try {
      await reviewService.create({ movie: id, rating: Number(reviewForm.rating), comment: reviewForm.comment });
      setReviewForm({ rating: 8, comment: "" });
      await loadReviews();
    } catch (err) {
      setActionError(err);
    }
  };

  if (loading) return <LoadingSpinner label="Loading movie..." />;
  if (error) return <ErrorMessage error={error} />;
  if (!movie) return null;

  return (
    <div className="movie-detail-page">
      {/* Hero Section */}
      <div className="movie-hero" style={{ backgroundImage: movie.poster ? `url(${movie.poster})` : 'none' }}>
        <div className="movie-hero-overlay">
          <div className="movie-hero-content">
            <div className="movie-hero-poster">
              {movie.poster && <img src={movie.poster} alt={movie.title} />}
            </div>
            <div className="movie-hero-info">
              <h1 className="movie-hero-title">{movie.title}</h1>
              <div className="movie-hero-meta">
                <span className="movie-rating">★ {movie.rating}/10</span>
                <span>{movie.release_year}</span>
                <span>{movie.duration_minutes} min</span>
                <span className="movie-age-rating">{movie.age_rating?.name || 'NR'}</span>
              </div>
              <p className="movie-hero-genre">{movie.genre?.name}</p>
              <p className="movie-hero-description">{movie.description}</p>
              
              {user?.role === "CUSTOMER" && (
                <div className="movie-hero-actions">
                  <button className="btn btn-primary btn-lg" onClick={handleReserve}>
                    ▶ Reserve Now
                  </button>
                  <button className="btn btn-secondary btn-lg" onClick={handleWishlist}>
                    + Add to Wishlist
                  </button>
                </div>
              )}
              {!user && (
                <div className="movie-hero-actions">
                  <button className="btn btn-primary btn-lg" onClick={() => navigate("/login")}>
                    Sign In to Rent
                  </button>
                </div>
              )}
              
              <ErrorMessage error={actionError} />
              {actionMessage && <div className="success-message">{actionMessage}</div>}
            </div>
          </div>
        </div>
      </div>

      {/* Content Sections */}
      <div className="movie-detail-content">
        {/* Trailer */}
        {movie.trailer_url && toEmbedUrl(movie.trailer_url) && (
          <section className="movie-section">
            <h2 className="section-title">Trailer</h2>
            <div className="trailer-wrapper">
              <iframe
                src={toEmbedUrl(movie.trailer_url)}
                title={`${movie.title} trailer`}
                allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
                allowFullScreen
              />
            </div>
          </section>
        )}

        {/* Cast */}
        {movie.cast_members && movie.cast_members.length > 0 && (
          <section className="movie-section">
            <h2 className="section-title">Cast</h2>
            <div className="cast-grid">
              {movie.cast_members.map((member) => (
                <div key={member.id} className="cast-card">
                  <div className="cast-photo">
                    {member.photo_url ? (
                      <img src={member.photo_url} alt={member.actor_name} />
                    ) : (
                      <div className="cast-photo-placeholder">{member.actor_name[0]}</div>
                    )}
                  </div>
                  <div className="cast-name">{member.actor_name}</div>
                  {member.character_name && <div className="cast-character muted">as {member.character_name}</div>}
                </div>
              ))}
            </div>
          </section>
        )}

        {/* Reviews */}
        <section className="movie-section">
          <h2 className="section-title">Customer Reviews</h2>
          {user?.role === "CUSTOMER" && (
            <form className="review-form" onSubmit={handleReviewSubmit}>
              <label>
                Your Rating
                <input
                  type="number" min="1" max="10" value={reviewForm.rating}
                  onChange={(e) => setReviewForm({ ...reviewForm, rating: e.target.value })}
                />
              </label>
              <textarea
                placeholder="Share your thoughts about this movie..."
                value={reviewForm.comment}
                onChange={(e) => setReviewForm({ ...reviewForm, comment: e.target.value })}
              />
              <button className="btn btn-primary" type="submit">Submit Review</button>
            </form>
          )}
          {reviews.length === 0 ? (
            <p className="empty-state">No reviews yet. Be the first to review!</p>
          ) : (
            <ul className="review-list">
              {reviews.map((r) => (
                <li key={r.id} className="review-item">
                  <strong>★ {r.rating}/10</strong> — {r.comment || <span className="muted">No comment</span>}
                  <span className="muted"> · {r.customer_number}</span>
                </li>
              ))}
            </ul>
          )}
        </section>
      </div>
    </div>
  );
}
