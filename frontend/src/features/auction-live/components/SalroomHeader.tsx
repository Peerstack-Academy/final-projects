import { useNavigate } from 'react-router-dom';
import { SUPPORTED_CURRENCIES, useCurrency } from '../context/CurrencyContext';
import { useTheme } from '../context/ThemeContext';
import { useCurrentUser } from '@/shared/hooks/useCurrentUser';
import ConnectionStatus from './ConnectionStatus';
import type { ConnectionState } from '../types/auctionLive.types';

interface Props {
  connectionState: ConnectionState;
  onReconnect: () => void;
}

export default function SalroomHeader({ connectionState, onReconnect }: Props) {
  const { displayCurrency, setDisplayCurrency } = useCurrency();
  const { theme, setTheme } = useTheme();
  const { userId } = useCurrentUser();
  const navigate = useNavigate();

  function handleSignOut() {
    localStorage.removeItem('auctionhub_token');
    navigate('/login');
  }

  return (
    <header
      style={{
        position: 'sticky',
        top: 0,
        zIndex: 40,
        display: 'flex',
        alignItems: 'center',
        gap: 22,
        padding: '15px 28px',
        background: 'var(--surface)',
        borderBottom: '1px solid var(--line)',
        boxShadow: '0 1px 0 var(--shadow)',
      }}
    >
      <div style={{ display: 'flex', alignItems: 'baseline', gap: 11 }}>
        <span
          style={{
            fontFamily: "'Spectral', serif",
            fontWeight: 600,
            fontSize: 23,
            letterSpacing: '.01em',
            color: 'var(--ink)',
          }}
        >
          AuctionHub
        </span>
        <span
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: 6,
            fontFamily: "'IBM Plex Mono', monospace",
            fontSize: 10,
            letterSpacing: '.16em',
            color: 'var(--accent)',
            fontWeight: 600,
          }}
        >
          <span
            className="pulse-dot"
            style={{
              width: 6,
              height: 6,
              borderRadius: '50%',
              background: 'var(--accent)',
            }}
          />
          SALEROOM
        </span>
      </div>

      <div style={{ flex: 1 }} />

      <ConnectionStatus state={connectionState} onReconnect={onReconnect} />

      <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'flex-end', gap: 5 }}>
        <div
          style={{
            display: 'flex',
            gap: 2,
            padding: 3,
            background: 'var(--surface-2)',
            border: '1px solid var(--line)',
            borderRadius: 999,
          }}
        >
          {SUPPORTED_CURRENCIES.map((code) => {
            const active = displayCurrency === code;
            return (
              <button
                key={code}
                onClick={() => setDisplayCurrency(code)}
                style={{
                  padding: '5px 11px',
                  border: 'none',
                  borderRadius: 999,
                  cursor: 'pointer',
                  fontFamily: "'IBM Plex Mono', monospace",
                  fontSize: 12,
                  fontWeight: 600,
                  letterSpacing: '.04em',
                  background: active ? 'var(--accent)' : 'transparent',
                  color: active ? 'var(--accent-bg)' : 'var(--ink-2)',
                  transition: 'all 0.15s',
                }}
              >
                {code}
              </button>
            );
          })}
        </div>
        <span style={{ fontSize: 10, letterSpacing: '.04em', color: 'var(--ink-3)' }}>
          Rates via Frankfurter · ECB · hourly
        </span>
      </div>

      {userId === null ? (
        <button
          onClick={() => navigate('/login')}
          style={{
            padding: '8px 18px',
            border: '1px solid var(--accent)',
            borderRadius: 5,
            background: 'transparent',
            color: 'var(--accent)',
            fontFamily: "'Hanken Grotesk', system-ui, sans-serif",
            fontWeight: 700,
            fontSize: 13,
            cursor: 'pointer',
            whiteSpace: 'nowrap',
          }}
        >
          Sign in to bid
        </button>
      ) : (
        <button
          onClick={handleSignOut}
          style={{
            padding: '8px 18px',
            border: '1px solid var(--line)',
            borderRadius: 5,
            background: 'transparent',
            color: 'var(--ink-3)',
            fontFamily: "'Hanken Grotesk', system-ui, sans-serif",
            fontSize: 13,
            cursor: 'pointer',
            whiteSpace: 'nowrap',
          }}
        >
          Sign out
        </button>
      )}

      <div
        style={{
          display: 'flex',
          gap: 2,
          padding: 3,
          background: 'var(--surface-2)',
          border: '1px solid var(--line)',
          borderRadius: 999,
        }}
      >
        {(['light', 'dark'] as const).map((t) => {
          const active = theme === t;
          return (
            <button
              key={t}
              onClick={() => setTheme(t)}
              style={{
                padding: '6px 13px',
                border: 'none',
                borderRadius: 999,
                cursor: 'pointer',
                fontSize: 12,
                fontWeight: 600,
                background: active ? 'var(--ink)' : 'transparent',
                color: active ? 'var(--surface)' : 'var(--ink-2)',
                transition: 'all 0.15s',
              }}
            >
              {t === 'light' ? 'Light' : 'Dark'}
            </button>
          );
        })}
      </div>
    </header>
  );
}
