import { useEffect, useState } from "react";

import ErrorMessage from "../../components/ErrorMessage";
import LoadingSpinner from "../../components/LoadingSpinner";
import StatusBadge from "../../components/StatusBadge";
import Table from "../../components/Table";
import { rentalService } from "../../services/rentalService";

export default function OverdueRentals() {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    rentalService.list().then((data) => setItems((data.results || []).filter((r) => r.status === "OVERDUE"))).catch(setError).finally(() => setLoading(false));
  }, []);

  if (loading) return <LoadingSpinner label="Loading overdue rentals..." />;

  return (
    <main className="page">
      <h1>Overdue Rentals</h1>
      <ErrorMessage error={error} />
      <Table
        columns={["Reference", "Customer", "Due date", "Total", "Status"]}
        rows={items}
        emptyLabel="No overdue rentals at your branch."
        renderRow={(r) => (
          <tr key={r.id}>
            <td>{r.checkout_reference.slice(0, 8)}</td>
            <td>{r.customer_number}</td>
            <td>{new Date(r.due_date).toLocaleDateString()}</td>
            <td>${r.total_amount}</td>
            <td><StatusBadge status={r.status} /></td>
          </tr>
        )}
      />
    </main>
  );
}
