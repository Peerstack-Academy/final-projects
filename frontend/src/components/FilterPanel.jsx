export default function FilterPanel({ genres, selectedGenre, onGenreChange, availableOnly, onAvailableOnlyChange }) {
  return (
    <div className="filter-panel">
      <select value={selectedGenre} onChange={(e) => onGenreChange(e.target.value)}>
        <option value="">All genres</option>
        {genres.map((g) => (
          <option key={g.id} value={g.name}>{g.name}</option>
        ))}
      </select>
      <label className="filter-checkbox">
        <input type="checkbox" checked={availableOnly} onChange={(e) => onAvailableOnlyChange(e.target.checked)} />
        Available now
      </label>
    </div>
  );
}
