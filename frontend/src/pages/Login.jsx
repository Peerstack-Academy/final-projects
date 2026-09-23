import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";

import ErrorMessage from "../components/ErrorMessage";
import GoogleLoginButton from "../components/GoogleLoginButton";
import PasswordInput from "../components/PasswordInput";
import { useAuth } from "../context/AuthContext";

export default function Login() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState(null);
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (event) => {
    event.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      const user = await login(email, password);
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
        <h1>Sign in</h1>
        
        <GoogleLoginButton mode="login" />
        
        <div className="auth-divider">
          <span>or continue with email</span>
        </div>
        
        <form onSubmit={handleSubmit} className="auth-form">
          <label>
            Email
            <input type="email" required value={email} onChange={(e) => setEmail(e.target.value)} />
          </label>
          <label>
            Password
            <PasswordInput required value={password} onChange={(e) => setPassword(e.target.value)} />
          </label>
          <ErrorMessage error={error} fallback="Login failed. Check your credentials." />
          <button className="btn btn-primary" type="submit" disabled={submitting}>
            {submitting ? "Signing in..." : "Log in"}
          </button>
        </form>
        
        <p className="auth-footer">
          No account yet? <Link to="/register">Sign up</Link>
        </p>
      </div>
    </main>
  );
}
