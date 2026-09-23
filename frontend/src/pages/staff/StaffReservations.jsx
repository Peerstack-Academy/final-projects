import { useEffect, useState } from "react";

import ErrorMessage from "../../components/ErrorMessage";
import LoadingSpinner from "../../components/LoadingSpinner";
import StatusBadge from "../../components/StatusBadge";
import Table from "../../components/Table";
import { reservationService } from "../../services/reservationService";

export default function StaffReservations() {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    reservationService.list().then((data) => setItems(data.results || [])).catch(setError).finally(() => setLoading(false));
  }, []);

  if (loading) return <LoadingSpinner label="Loading branch reservations..." />;

  return (
    <main className="page">
      <h1>Branch Reservations</h1>
      <ErrorMessage error={error} />
      <Table
        columns={["Customer", "Movie", "Status", "Expires"]}
        rows={items}
        emptyLabel="No reservations at your branch right now."
        renderRow={(r) => (
          <tr key={r.id}>
            <td>{r.customer_number}</td>
            <td>{r.movie_title}</td>
            <td><StatusBadge status={r.status} /></td>
            <td>{new Date(r.expires_at).toLocaleString()}</td>
          </tr>
        )}
      />
    </main>
  );
}
