import type { ListingSummary, AuctionStatus } from '../types/auctionLive.types';

interface Props {
  listing: ListingSummary;
  status: AuctionStatus;
  isMine: boolean;
}

const STATUS_VIZ: Record<AuctionStatus, { label: string; bg: string; ink: string }> = {
  LIVE: { label: 'LIVE', bg: 'var(--live-bg)', ink: 'var(--live)' },
  SCHEDULED: { label: 'SCHEDULED', bg: 'var(--sched-bg)', ink: 'var(--sched)' },
  ENDED: { label: 'ENDED', bg: 'var(--ended-bg)', ink: 'var(--ended)' },
  SETTLED: { label: 'SETTLED', bg: 'var(--ended-bg)', ink: 'var(--ended)' },
  CANCELLED: { label: 'CANCELLED', bg: 'var(--ended-bg)', ink: 'var(--down)' },
};

export default function AuctionHeader({ listing, status, isMine }: Props) {
  const sv = STATUS_VIZ[status] ?? STATUS_VIZ['ENDED'];

  return (
    <>
      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          gap: 12,
          marginBottom: 14,
        }}
      >
        <span
          style={{
            fontFamily: "'IBM Plex Mono', monospace",
            fontSize: 13,
            letterSpacing: '.12em',
            color: 'var(--ink-3)',
          }}
        >
          LOT {listing.lotNumber}
        </span>
        <span style={{ width: 1, height: 14, background: 'var(--line)' }} />
        <span
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: 6,
            padding: '4px 11px',
            borderRadius: 999,
            fontSize: 10,
            fontWeight: 700,
            letterSpacing: '.12em',
            background: sv.bg,
            color: sv.ink,
          }}
        >
          {sv.label}
        </span>
        {isMine && (
          <span
            style={{
              padding: '4px 11px',
              borderRadius: 999,
              fontSize: 10,
              fontWeight: 700,
              letterSpacing: '.1em',
              background: 'var(--accent-bg)',
              color: 'var(--accent)',
            }}
          >
            YOUR LISTING
          </span>
        )}
      </div>

      <h1
        style={{
          fontFamily: "'Spectral', serif",
          fontSize: 38,
          fontWeight: 600,
          lineHeight: 1.08,
          margin: '0 0 6px',
          color: 'var(--ink)',
          letterSpacing: '-.01em',
        }}
      >
        {listing.title}
      </h1>

      <p style={{ margin: '0 0 22px', fontSize: 14, color: 'var(--ink-2)' }}>
        Consigned by {listing.ownerDisplayName} · {listing.car.body}
      </p>
    </>
  );
}
