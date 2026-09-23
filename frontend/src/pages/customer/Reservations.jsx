import { useEffect, useState } from "react";

import ErrorMessage from "../../components/ErrorMessage";
import LoadingSpinner from "../../components/LoadingSpinner";
import StatusBadge from "../../components/StatusBadge";
import { reservationService } from "../../services/reservationService";
import { rentalService } from "../../services/rentalService";

export default function Reservations() {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [message, setMessage] = useState(null);

  const load = () =>
    reservationService.list().then((data) => setItems(data.results || [])).catch(setError).finally(() => setLoading(false));

  useEffect(() => { load(); }, []);

  const handleCancel = async (id) => {
    setError(null);
    try {
      await reservationService.cancel(id);
      load();
    } catch (err) {
      setError(err);
    }
  };

  const handleCheckout = async (reservationId) => {
    setError(null);
    setMessage(null);
    try {
      const rental = await rentalService.checkout([{ reservation: reservationId }]);
      setMessage(`Checked out — go to My Rentals to pay for rental ${rental.checkout_reference.slice(0, 8)}.`);
      load();
    } catch (err) {
      setError(err);
    }
  };

  if (loading) return <LoadingSpinner label="Loading reservations..." />;

  return (
    <main className="page">
      <h1>My Reservations</h1>
      <ErrorMessage error={error} />
      {message && <p className="success-message">{message}</p>}
      {items.length === 0 ? (
        <p className="empty-state">No active reservations.</p>
      ) : (
        <ul className="simple-list">
          {items.map((r) => (
            <li key={r.id}>
              <div>
                <strong>{r.movie_title}</strong> <StatusBadge status={r.status} />
                <div className="muted">Expires {new Date(r.expires_at).toLocaleString()}</div>
              </div>
              {r.status === "ACTIVE" && (
                <div className="action-row">
                  <button className="btn btn-primary btn-sm" onClick={() => handleCheckout(r.id)}>Checkout</button>
                  <button className="btn btn-secondary btn-sm" onClick={() => handleCancel(r.id)}>Cancel</button>
                </div>
              )}
            </li>
          ))}
        </ul>
      )}
    </main>
  );
}
