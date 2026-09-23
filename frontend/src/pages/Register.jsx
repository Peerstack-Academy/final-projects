import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext.jsx";

export default function Register() {
  const { registerCustomer } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState({
    email: "", password: "", first_name: "", last_name: "", phone_number: "",
  });
  const [error, setError] = useState("");

  const update = (field) => (e) => setForm({ ...form, [field]: e.target.value });

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    try {
      await registerCustomer(form);
      navigate("/products");
    } catch (err) {
      const data = err.response?.data;
      setError(typeof data === "object" ? JSON.stringify(data) : "Registration failed.");
    }
  };

  return (
    <div className="container">
      <span className="eyebrow">New here</span>
      <h2>Create an account</h2>
      {error && <div className="error">{error}</div>}
      <form onSubmit={submit}>
        <label>First name</label>
        <input value={form.first_name} onChange={update("first_name")} required />
        <label>Last name</label>
        <input value={form.last_name} onChange={update("last_name")} required />
        <label>Email</label>
        <input value={form.email} onChange={update("email")} type="email" required />
        <label>Password</label>
        <input value={form.password} onChange={update("password")} type="password" minLength={8} required />
        <label>Phone number</label>
        <input value={form.phone_number} onChange={update("phone_number")} />
        <button type="submit">Create account</button>
      </form>
    </div>
  );
}
