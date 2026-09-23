import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import ErrorMessage from "../../components/ErrorMessage";
import LoadingSpinner from "../../components/LoadingSpinner";
import { wishlistService } from "../../services/wishlistService";

export default function Wishlist() {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const load = () => wishlistService.list().then((data) => setItems(data.results || [])).catch(setError).finally(() => setLoading(false));

  useEffect(() => { load(); }, []);

  const handleRemove = async (id) => {
    try {
      await wishlistService.remove(id);
      setItems((prev) => prev.filter((i) => i.id !== id));
    } catch (err) {
      setError(err);
    }
  };

  if (loading) return <LoadingSpinner label="Loading wishlist..." />;

  return (
    <main className="page">
      <h1>My Wishlist</h1>
      <ErrorMessage error={error} />
      {items.length === 0 ? (
        <p className="empty-state">Your wishlist is empty. <Link to="/">Browse movies</Link> to add some.</p>
      ) : (
        <ul className="simple-list">
          {items.map((item) => (
            <li key={item.id}>
              <Link to={`/movies/${item.movie}`}>{item.movie_title}</Link>
              <button className="btn btn-secondary btn-sm" onClick={() => handleRemove(item.id)}>Remove</button>
            </li>
          ))}
        </ul>
      )}
    </main>
  );
}
