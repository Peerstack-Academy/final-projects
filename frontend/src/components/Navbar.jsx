import { Link, useLocation, useNavigate } from "react-router-dom";

import { useAuth } from "../context/AuthContext";

export default function Navbar() {
  const { user, logout } = useAuth();
  const location = useLocation();
  const navigate = useNavigate();

  const isHome = location.pathname === "/";

  const scrollToSection = (sectionId) => {
    if (!isHome) {
      // If not on home page, navigate there first then scroll
      navigate("/");
      setTimeout(() => {
        const el = document.getElementById(sectionId);
        if (el) el.scrollIntoView({ behavior: "smooth", block: "start" });
      }, 100);
    } else {
      const el = document.getElementById(sectionId);
      if (el) el.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  };

  return (
    <nav className="navbar">
      <div className="navbar-left">
        <Link to="/" className="navbar-brand">
          <img src="/logo.svg" alt="MovieVault" className="navbar-logo" />
        </Link>
      </div>
      
      <div className="navbar-center">
        <button className="nav-link" onClick={() => scrollToSection("popular")}>
          Popular
        </button>
        <button className="nav-link" onClick={() => scrollToSection("top-rated")}>
          Top Rated
        </button>
        <button className="nav-link" onClick={() => scrollToSection("new-releases")}>
          New Releases
        </button>
      </div>
      
      <div className="navbar-right">
        {user?.role === "CUSTOMER" && (
          <div className="nav-dropdown">
            <span className="nav-user">My Account ▾</span>
            <div className="nav-dropdown-menu">
              <Link to="/customer">Dashboard</Link>
              <Link to="/customer/wishlist">Wishlist</Link>
              <Link to="/customer/reservations">Reservations</Link>
              <Link to="/customer/rentals">My Rentals</Link>
              <Link to="/customer/profile">Profile</Link>
            </div>
          </div>
        )}
        {user?.role === "STAFF" && (
          <div className="nav-dropdown">
            <span className="nav-user">Staff ▾</span>
            <div className="nav-dropdown-menu">
              <Link to="/staff">Dashboard</Link>
              <Link to="/staff/returns">Returns</Link>
              <Link to="/staff/reservations">Reservations</Link>
              <Link to="/staff/overdue">Overdue</Link>
            </div>
          </div>
        )}
        {user?.role === "ADMIN" && (
          <div className="nav-dropdown">
            <span className="nav-user">Admin ▾</span>
            <div className="nav-dropdown-menu">
              <Link to="/admin">Dashboard</Link>
              <Link to="/admin/movies">Movies</Link>
              <Link to="/admin/catalog">Catalog</Link>
              <Link to="/admin/branches">Branches</Link>
              <Link to="/admin/people">People</Link>
            </div>
          </div>
        )}
        {user ? (
          <button className="btn btn-nav" onClick={logout}>Sign Out</button>
        ) : (
          <Link to="/login" className="btn btn-nav">Sign In</Link>
        )}
      </div>
    </nav>
  );
}
