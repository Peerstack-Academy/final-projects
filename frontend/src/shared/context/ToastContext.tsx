import { createContext, useCallback, useContext, useState } from 'react';

export type ToastKind =
  | 'placed'
  | 'outbid'
  | 'conflict'
  | 'self'
  | 'error'
  | 'ended'
  | 'activated'
  | 'achievement';

export interface Toast {
  id: string;
  title: string;
  body: string;
  accent: string;
}

interface ToastContextValue {
  toasts: Toast[];
  push: (kind: ToastKind, title: string, body: string) => void;
}

const ToastContext = createContext<ToastContextValue | null>(null);

let _tid = 0;

function accentFor(kind: ToastKind): string {
  if (kind === 'achievement') return 'var(--accent)';
  if (kind === 'conflict' || kind === 'self' || kind === 'error' || kind === 'outbid')
    return 'var(--down)';
  if (kind === 'ended') return 'var(--ink-3)';
  return 'var(--live)';
}

export function ToastProvider({ children }: { children: React.ReactNode }) {
  const [toasts, setToasts] = useState<Toast[]>([]);

  const push = useCallback((kind: ToastKind, title: string, body: string) => {
    const id = `t${++_tid}`;
    const accent = accentFor(kind);
    setToasts((prev) => [{ id, title, body, accent }, ...prev].slice(0, 4));
    setTimeout(() => {
      setToasts((prev) => prev.filter((t) => t.id !== id));
    }, 4800);
  }, []);

  return (
    <ToastContext.Provider value={{ toasts, push }}>
      {children}
      <div
        style={{
          position: 'fixed',
          right: 22,
          bottom: 22,
          zIndex: 60,
          display: 'flex',
          flexDirection: 'column',
          gap: 10,
          width: 330,
        }}
      >
        {toasts.map((t) => (
          <div
            key={t.id}
            className="toast-in"
            style={{
              display: 'flex',
              gap: 11,
              padding: '13px 15px',
              borderRadius: 7,
              background: 'var(--surface)',
              border: '1px solid var(--line)',
              boxShadow: '0 8px 26px var(--shadow)',
            }}
          >
            <span
              style={{
                flex: 'none',
                width: 4,
                borderRadius: 3,
                background: t.accent,
              }}
            />
            <div style={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
              <span style={{ fontSize: 12, fontWeight: 700, color: 'var(--ink)' }}>
                {t.title}
              </span>
              <span style={{ fontSize: 12, color: 'var(--ink-2)', lineHeight: 1.35 }}>
                {t.body}
              </span>
            </div>
          </div>
        ))}
      </div>
    </ToastContext.Provider>
  );
}

export function useToast(): ToastContextValue {
  const ctx = useContext(ToastContext);
  if (!ctx) throw new Error('useToast must be inside ToastProvider');
  return ctx;
}
