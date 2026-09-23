import { useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import type { AuctionStatus, AuctionSummary } from '../types/auctionLive.types';
import { formatMoney } from '../utils/money';
import { useCurrency } from '../context/CurrencyContext';
import { getTodaySaleroom } from '../api/auctionLiveApi';

interface Props {
  selectedAuctionId: string;
  now: number;
}

const STATUS_VIZ: Record<AuctionStatus, { label: string; bg: string; ink: string }> = {
  LIVE: { label: 'LIVE', bg: 'var(--live-bg)', ink: 'var(--live)' },
  SCHEDULED: { label: 'SCHEDULED', bg: 'var(--sched-bg)', ink: 'var(--sched)' },
  ENDED: { label: 'ENDED', bg: 'var(--ended-bg)', ink: 'var(--ended)' },
  SETTLED: { label: 'SETTLED', bg: 'var(--ended-bg)', ink: 'var(--ended)' },
  CANCELLED: { label: 'CANCELLED', bg: 'var(--ended-bg)', ink: 'var(--down)' },
};

function metaFor(lot: AuctionSummary, now: number): { text: string; ink: string } {
  if (lot.status === 'LIVE') {
    const ms = new Date(lot.endTime).getTime() - now;
    const s = Math.max(0, Math.floor(ms / 1000));
    const m = Math.floor(s / 60);
    const h = Math.floor(m / 60);
    const display =
      h > 0 ? `${h}h ${m % 60}m left` : m > 0 ? `${m}m ${s % 60}s left` : `${s}s left`;
    return { text: display, ink: 'var(--live)' };
  }
  if (lot.status === 'SCHEDULED' && lot.scheduledStart) {
    const ms = new Date(lot.scheduledStart).getTime() - now;
    const m = Math.max(0, Math.floor(ms / 60000));
    return { text: `in ${m}m`, ink: 'var(--sched)' };
  }
  return { text: `${lot.bidCount} bids`, ink: 'var(--ink-3)' };
}

export default function LotRail({ selectedAuctionId, now }: Props) {
  const { displayCurrency, rates } = useCurrency();
  const navigate = useNavigate();

  const { data: lots = [] } = useQuery({
    queryKey: ['saleroom', displayCurrency],
    queryFn: () => getTodaySaleroom(displayCurrency),
    refetchInterval: 30_000,
  });

  return (
    <aside
      style={{
        width: 286,
        flexShrink: 0,
        borderRight: '1px solid var(--line)',
        background: 'var(--surface)',
      }}
    >
      <div
        style={{
          padding: '18px 20px 12px',
          display: 'flex',
          alignItems: 'baseline',
          justifyContent: 'space-between',
          borderBottom: '1px solid var(--line)',
        }}
      >
        <span
          style={{
            fontFamily: "'Spectral', serif",
            fontSize: 17,
            fontWeight: 600,
            color: 'var(--ink)',
          }}
        >
          Today's Saleroom
        </span>
        <span
          style={{
            fontFamily: "'IBM Plex Mono', monospace",
            fontSize: 12,
            color: 'var(--ink-3)',
          }}
        >
          {lots.length} lots
        </span>
      </div>

      {lots.map((lot) => {
        const sv = STATUS_VIZ[lot.status] ?? STATUS_VIZ['ENDED'];
        const meta = metaFor(lot, now);
        const isSelected = String(lot.id) === selectedAuctionId;

        return (
          <button
            key={lot.id}
            onClick={() => navigate(`/auctions/${lot.id}`)}
            style={{
              display: 'flex',
              flexDirection: 'column',
              gap: 9,
              width: '100%',
              textAlign: 'left',
              padding: '15px 19px',
              border: 'none',
              borderLeft: `3px solid ${isSelected ? 'var(--accent)' : 'transparent'}`,
              borderBottom: '1px solid var(--line)',
              background: isSelected ? 'var(--surface-2)' : 'transparent',
              cursor: 'pointer',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
              <span
                style={{
                  fontFamily: "'IBM Plex Mono', monospace",
                  fontSize: 11,
                  letterSpacing: '.1em',
                  color: 'var(--ink-3)',
                }}
              >
                LOT {lot.listing.lotNumber}
              </span>
              <span
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: 5,
                  padding: '3px 8px',
                  borderRadius: 999,
                  fontSize: 9,
                  fontWeight: 700,
                  letterSpacing: '.1em',
                  background: sv.bg,
                  color: sv.ink,
                }}
              >
                {sv.label}
              </span>
            </div>
            <span
              style={{
                fontFamily: "'Spectral', serif",
                fontSize: 16,
                fontWeight: 500,
                lineHeight: 1.25,
                color: 'var(--ink)',
              }}
            >
              {lot.listing.title}
            </span>
            <div
              style={{
                display: 'flex',
                alignItems: 'baseline',
                justifyContent: 'space-between',
                gap: 8,
              }}
            >
              <span
                style={{
                  fontFamily: "'IBM Plex Mono', monospace",
                  fontSize: 14,
                  fontWeight: 600,
                  color: 'var(--ink)',
                }}
              >
                {formatMoney(lot.currentPrice, displayCurrency, rates)}
              </span>
              <span
                style={{
                  fontFamily: "'IBM Plex Mono', monospace",
                  fontSize: 11,
                  color: meta.ink,
                }}
              >
                {meta.text}
              </span>
            </div>
          </button>
        );
      })}
    </aside>
  );
}
