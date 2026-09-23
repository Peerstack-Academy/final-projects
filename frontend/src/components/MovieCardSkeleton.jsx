export default function MovieCardSkeleton() {
  return (
    <div className="movie-card skeleton-card">
      <div className="movie-card-poster">
        <div className="skeleton skeleton-poster" />
      </div>
      <div className="movie-card-body">
        <div className="skeleton skeleton-title" />
        <div className="skeleton skeleton-meta" />
        <div className="skeleton skeleton-badge" />
      </div>
    </div>
  );
}
