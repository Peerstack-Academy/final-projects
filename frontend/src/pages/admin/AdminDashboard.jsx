import { Link } from "react-router-dom";

import { useAuth } from "../../context/AuthContext";

export default function AdminDashboard() {
  const { user } = useAuth();
  return (
    <main className="page">
      <h1>Admin — {user?.email}</h1>
      <div className="dashboard-links">
        <Link className="dashboard-tile" to="/admin/movies">Movies</Link>
        <Link className="dashboard-tile" to="/admin/catalog">Genres / Formats / Age Ratings</Link>
        <Link className="dashboard-tile" to="/admin/branches">Branches</Link>
        <Link className="dashboard-tile" to="/admin/people">Create Customer / Staff</Link>
      </div>
    </main>
  );
}
