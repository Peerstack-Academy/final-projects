import { Link } from "react-router-dom";

import { useAuth } from "../../context/AuthContext";

export default function CustomerDashboard() {
  const { user } = useAuth();
  return (
    <main className="page">
      <h1>Welcome, {user?.email}</h1>
      <div className="dashboard-links">
        <Link className="dashboard-tile" to="/customer/profile">My Profile</Link>
        <Link className="dashboard-tile" to="/customer/wishlist">Wishlist</Link>
        <Link className="dashboard-tile" to="/customer/reservations">Reservations</Link>
        <Link className="dashboard-tile" to="/customer/rentals">My Rentals</Link>
        <Link className="dashboard-tile" to="/">Browse Movies</Link>
      </div>
    </main>
  );
}
