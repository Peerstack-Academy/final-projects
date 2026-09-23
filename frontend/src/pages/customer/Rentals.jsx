import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import ErrorMessage from "../../components/ErrorMessage";
import LoadingSpinner from "../../components/LoadingSpinner";
import StatusBadge from "../../components/StatusBadge";
import { rentalService } from "../../services/rentalService";

export default function Rentals() {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    rentalService.list().then((data) => setItems(data.results || [])).catch(setError).finally(() => setLoading(false));
  }, []);

  if (loading) return <LoadingSpinner label="Loading rentals..." />;

  return (
    <main className="page">
      <h1>My Rentals</h1>
      <ErrorMessage error={error} />
      {items.length === 0 ? (
        <p className="empty-state">No rentals yet. Reserve a movie to get started.</p>
      ) : (
        <ul className="simple-list">
          {items.map((r) => (
            <li key={r.id}>
              <div>
                <strong>{r.checkout_reference.slice(0, 8)}</strong> <StatusBadge status={r.status} />
                <div className="muted">
                  {r.items.length} item(s) · Total ${r.total_amount}
                  {r.due_date && ` · Due ${new Date(r.due_date).toLocaleDateString()}`}
                </div>
              </div>
              <Link className="btn btn-secondary btn-sm" to={`/customer/rentals/${r.id}`}>View</Link>
            </li>
          ))}
        </ul>
      )}
    </main>
  );
}
