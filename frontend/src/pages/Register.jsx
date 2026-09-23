import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";

import ErrorMessage from "../components/ErrorMessage";
import GoogleLoginButton from "../components/GoogleLoginButton";
import PasswordInput from "../components/PasswordInput";
import { apiClient } from "../services/apiClient";
import { useAuth } from "../context/AuthContext";

const EMPTY_FORM = { email: "", password: "", first_name: "", last_name: "", date_of_birth: "" };

export default function Register() {
  const navigate = useNavigate();
  const { login } = useAuth();
  const [form, setForm] = useState(EMPTY_FORM);
  const [error, setError] = useState(null);
  const [submitting, setSubmitting] = useState(false);

  const handleChange = (field) => (e) => setForm({ ...form, [field]: e.target.value });

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      await apiClient.post("/auth/register/", form);
      const user = await login(form.email, form.password);
      navigate(`/${user.role.toLowerCase()}`);
    } catch (err) {
      setError(err);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <main className="page auth-page">
      <div className="auth-container">
        <h1>Create your account</h1>
        
        <GoogleLoginButton mode="signup" />
        
        <div className="auth-divider">
          <span>or continue with email</span>
        </div>
        
        <form onSubmit={handleSubmit} className="auth-form">
          <label>
            Email
            <input type="email" required value={form.email} onChange={handleChange("email")} />
          </label>
          <label>
            Password
            <PasswordInput required value={form.password} onChange={handleChange("password")} />
          </label>
          <label>
            First name
            <input required value={form.first_name} onChange={handleChange("first_name")} />
          </label>
          <label>
            Last name
            <input required value={form.last_name} onChange={handleChange("last_name")} />
          </label>
          <label>
            Date of birth
            <input type="date" required value={form.date_of_birth} onChange={handleChange("date_of_birth")} />
          </label>
          <ErrorMessage error={error} />
          <button className="btn btn-primary" type="submit" disabled={submitting}>
            {submitting ? "Creating account..." : "Sign up"}
          </button>
        </form>
        
        <p className="auth-footer">
          Already have an account? <Link to="/login">Sign in</Link>
        </p>
      </div>
    </main>
  );
}
