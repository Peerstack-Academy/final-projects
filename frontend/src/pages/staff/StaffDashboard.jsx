import { Link } from "react-router-dom";

import { useAuth } from "../../context/AuthContext";

export default function StaffDashboard() {
  const { user } = useAuth();
  return (
    <main className="page">
      <h1>Staff Desk — {user?.email}</h1>
      <div className="dashboard-links">
        <Link className="dashboard-tile" to="/staff/returns">Process Returns</Link>
        <Link className="dashboard-tile" to="/staff/reservations">Branch Reservations</Link>
        <Link className="dashboard-tile" to="/staff/overdue">Overdue Rentals</Link>
      </div>
    </main>
  );
}
