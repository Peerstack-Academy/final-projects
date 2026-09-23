import React from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext.jsx";

export default function NavBar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  return (
    <div className="navbar">
      <Link to="/products" className="brand">
        <span className="mark">✦</span> General Goods
      </Link>
      <div className="nav-links">
        <Link to="/products" className="nav-link">Catalog</Link>
        {user?.role === "CUSTOMER" && <Link to="/cart" className="nav-link">Cart</Link>}
        {user && <Link to="/orders" className="nav-link">Orders</Link>}
        {user ? (
          <>
            <span className="role-chip">{user.role}</span>
            <button className="secondary" style={{ marginLeft: 12 }} onClick={() => { logout(); navigate("/login"); }}>
              Log out
            </button>
          </>
        ) : (
          <>
            <Link to="/login" className="nav-link">Log in</Link>
            <Link to="/register" className="nav-link">Register</Link>
          </>
        )}
      </div>
    </div>
  );
}
