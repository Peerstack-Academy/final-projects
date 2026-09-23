import { useState } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { useTheme } from '@/features/auction-live/context/ThemeContext';

type Mode = 'login' | 'register';

interface TokenResponse {
  token: string;
  userId: number;
  displayName: string;
}

export default function AuthPage() {
  const { vars } = useTheme();
  const navigate = useNavigate();
  const location = useLocation();
  const returnTo = (location.state as { from?: string } | null)?.from ?? '/';

  const [mode, setMode] = useState<Mode>('login');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [displayName, setDisplayName] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setLoading(true);

    const url =
      mode === 'login' ? '/api/v1/auth/login' : '/api/v1/auth/register';
    const body =
      mode === 'login'
        ? { email, password }
        : { email, password, displayName };

    try {
      const res = await fetch(url, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body),
      });

      if (res.status === 400) {
        setError('Email already registered. Try logging in.');
        return;
      }
      if (res.status === 401) {
        setError('Incorrect email or password.');
        return;
      }
      if (!res.ok) {
        setError('Something went wrong. Please try again.');
        return;
      }

      const data: TokenResponse = await res.json();
      localStorage.setItem('auctionhub_token', data.token);
      navigate(returnTo, { replace: true });
    } catch {
      setError('Could not reach the server. Is the backend running?');
    } finally {
      setLoading(false);
    }
  }

  const root: React.CSSProperties = {
    ...(vars as React.CSSProperties),
    minHeight: '100vh',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    background: 'var(--paper)',
    color: 'var(--ink)',
    fontFamily: "'Hanken Grotesk', system-ui, sans-serif",
    WebkitFontSmoothing: 'antialiased',
  };

  const card: React.CSSProperties = {
    width: 380,
    padding: '36px 32px',
    border: '1px solid var(--line)',
    borderRadius: 8,
    background: 'var(--surface)',
    boxShadow: '0 2px 12px var(--shadow)',
  };

  const inputStyle: React.CSSProperties = {
    width: '100%',
    padding: '11px 14px',
    border: '1px solid var(--line)',
    borderRadius: 5,
    background: 'var(--paper)',
    color: 'var(--ink)',
    fontFamily: "'Hanken Grotesk', system-ui, sans-serif",
    fontSize: 14,
    outline: 'none',
    boxSizing: 'border-box',
  };

  const labelStyle: React.CSSProperties = {
    display: 'block',
    fontSize: 11,
    fontWeight: 700,
    letterSpacing: '.12em',
    textTransform: 'uppercase',
    color: 'var(--ink-3)',
    marginBottom: 6,
  };

  const btnStyle: React.CSSProperties = {
    width: '100%',
    padding: '12px 0',
    border: 'none',
    borderRadius: 5,
    background: loading ? 'var(--line)' : 'var(--accent)',
    color: loading ? 'var(--ink-3)' : 'var(--accent-bg)',
    fontFamily: "'Hanken Grotesk', system-ui, sans-serif",
    fontWeight: 700,
    fontSize: 14,
    letterSpacing: '.04em',
    cursor: loading ? 'not-allowed' : 'pointer',
    marginTop: 8,
  };

  return (
    <div style={root}>
      <div style={card}>
        <div style={{ marginBottom: 28, textAlign: 'center' }}>
          <div
            style={{
              fontFamily: "'Spectral', Georgia, serif",
              fontSize: 22,
              fontWeight: 700,
              letterSpacing: '.04em',
              color: 'var(--ink)',
              marginBottom: 4,
            }}
          >
            AuctionHub
          </div>
          <div style={{ fontSize: 13, color: 'var(--ink-3)' }}>
            {mode === 'login' ? 'Sign in to place bids' : 'Create an account to bid'}
          </div>
        </div>

        <div
          style={{
            display: 'flex',
            border: '1px solid var(--line)',
            borderRadius: 5,
            overflow: 'hidden',
            marginBottom: 24,
          }}
        >
          {(['login', 'register'] as Mode[]).map((m) => (
            <button
              key={m}
              onClick={() => { setMode(m); setError(null); }}
              style={{
                flex: 1,
                padding: '9px 0',
                border: 'none',
                background: mode === m ? 'var(--accent)' : 'transparent',
                color: mode === m ? 'var(--accent-bg)' : 'var(--ink-3)',
                fontFamily: "'Hanken Grotesk', system-ui, sans-serif",
                fontWeight: 700,
                fontSize: 12,
                letterSpacing: '.1em',
                textTransform: 'uppercase',
                cursor: 'pointer',
              }}
            >
              {m === 'login' ? 'Sign in' : 'Register'}
            </button>
          ))}
        </div>

        <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
          {mode === 'register' && (
            <div>
              <label style={labelStyle}>Display name</label>
              <input
                style={inputStyle}
                type="text"
                value={displayName}
                onChange={(e) => setDisplayName(e.target.value)}
                placeholder="Your name shown to other bidders"
                required
                autoComplete="name"
              />
            </div>
          )}

          <div>
            <label style={labelStyle}>Email</label>
            <input
              style={inputStyle}
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="you@example.com"
              required
              autoComplete="email"
            />
          </div>

          <div>
            <label style={labelStyle}>Password</label>
            <input
              style={inputStyle}
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••"
              required
              autoComplete={mode === 'login' ? 'current-password' : 'new-password'}
            />
          </div>

          {error && (
            <p
              style={{
                margin: 0,
                padding: '10px 12px',
                borderRadius: 4,
                background: 'color-mix(in srgb, var(--down) 12%, transparent)',
                border: '1px solid color-mix(in srgb, var(--down) 30%, transparent)',
                fontSize: 13,
                color: 'var(--down)',
              }}
            >
              {error}
            </p>
          )}

          <button type="submit" disabled={loading} style={btnStyle}>
            {loading ? 'Please wait…' : mode === 'login' ? 'Sign in' : 'Create account'}
          </button>
        </form>

        <p style={{ margin: '20px 0 0', textAlign: 'center', fontSize: 12, color: 'var(--ink-3)' }}>
          You can browse auctions without signing in.{' '}
          <button
            onClick={() => navigate('/')}
            style={{
              background: 'none',
              border: 'none',
              color: 'var(--accent)',
              fontSize: 12,
              cursor: 'pointer',
              padding: 0,
              fontFamily: 'inherit',
            }}
          >
            Go to saleroom →
          </button>
        </p>
      </div>
    </div>
  );
}
