import type { ConnectionState } from '../types/auctionLive.types';

interface Props {
  state: ConnectionState;
  onReconnect: () => void;
}

const LABEL: Record<ConnectionState, string> = {
  connecting: 'Connecting…',
  connected: 'Live',
  reconnecting: 'Reconnecting…',
  disconnected: 'Disconnected',
};

const COLOR: Record<ConnectionState, string> = {
  connecting: 'var(--sched)',
  connected: 'var(--live)',
  reconnecting: 'var(--sched)',
  disconnected: 'var(--down)',
};

export default function ConnectionStatus({ state, onReconnect }: Props) {
  if (state === 'connected') return null;

  return (
    <div
      style={{
        display: 'flex',
        alignItems: 'center',
        gap: 8,
        padding: '6px 12px',
        borderRadius: 999,
        background: 'var(--surface-2)',
        border: '1px solid var(--line)',
        fontSize: 11,
        fontFamily: "'IBM Plex Mono', monospace",
        letterSpacing: '.06em',
        color: COLOR[state],
      }}
    >
      <span
        style={{
          width: 6,
          height: 6,
          borderRadius: '50%',
          background: COLOR[state],
          flexShrink: 0,
        }}
      />
      {LABEL[state]}
      {state === 'disconnected' && (
        <button
          onClick={onReconnect}
          style={{
            marginLeft: 4,
            padding: '2px 8px',
            border: '1px solid var(--line)',
            borderRadius: 999,
            background: 'transparent',
            color: 'var(--ink-2)',
            fontSize: 10,
            fontFamily: "'IBM Plex Mono', monospace",
            cursor: 'pointer',
          }}
        >
          Reconnect
        </button>
      )}
    </div>
  );
}
