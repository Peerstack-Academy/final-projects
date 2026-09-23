import { Link } from "react-router-dom";

import StatusBadge from "./StatusBadge";

export default function MovieCard({ movie }) {
  return (
    <Link to={`/movies/${movie.id}`} className="movie-card">
      <div className="movie-card-poster">
        {movie.poster ? <img src={movie.poster} alt={movie.title} /> : <div className="movie-card-poster-placeholder">{movie.title[0]}</div>}
      </div>
      <div className="movie-card-body">
        <h3>{movie.title}</h3>
        <p className="movie-card-meta">
          {movie.release_year} · {movie.genre} · ★ {movie.rating}
        </p>
        <StatusBadge status={movie.available_copy_count > 0 ? "AVAILABLE" : "RENTED"} />
      </div>
    </Link>
  );
}
