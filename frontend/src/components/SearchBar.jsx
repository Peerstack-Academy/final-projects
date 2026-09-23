export default function SearchBar({ value, onChange, placeholder = "Search movies..." }) {
  return (
    <input
      className="search-bar"
      type="search"
      value={value}
      placeholder={placeholder}
      onChange={(e) => onChange(e.target.value)}
    />
  );
}
