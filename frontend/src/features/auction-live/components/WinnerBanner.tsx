import type { MoneyDto, AuctionStatus } from '../types/auctionLive.types';
import { formatMoney } from '../utils/money';
import { useCurrency } from '../context/CurrencyContext';

interface Props {
  status: AuctionStatus;
  winnerDisplayName: string | null;
  winningBid: MoneyDto | null;
  isCurrentUserWinner: boolean;
  onSettle?: () => void;
  canSettle?: boolean;
}

export default function WinnerBanner({
  status,
  winnerDisplayName,
  winningBid,
  isCurrentUserWinner,
  onSettle,
  canSettle,
}: Props) {
  const { displayCurrency, rates } = useCurrency();

  const caption =
    status === 'CANCELLED'
      ? 'Auction cancelled'
      : winnerDisplayName
        ? 'Sold'
        : 'No sale';

  return (
    <>
      <div
        style={{
          marginTop: 16,
          padding: '18px 16px',
          border: '1px solid var(--line)',
          borderRadius: 6,
          background: 'var(--surface-2)',
        }}
      >
        <span
          style={{
            fontSize: 10,
            letterSpacing: '.15em',
            textTransform: 'uppercase',
            fontWeight: 700,
            color: 'var(--ink-3)',
          }}
        >
          {caption}
        </span>

        {winnerDisplayName && winningBid && (
          <>
            <div
              style={{
                marginTop: 10,
                display: 'flex',
                alignItems: 'baseline',
                justifyContent: 'space-between',
              }}
            >
              <span
                style={{
                  fontFamily: "'Spectral', serif",
                  fontSize: 18,
                  fontWeight: 600,
                  color: isCurrentUserWinner ? 'var(--accent)' : 'var(--ink)',
                }}
              >
                {winnerDisplayName}
              </span>
              <span
                style={{
                  fontFamily: "'IBM Plex Mono', monospace",
                  fontSize: 18,
                  fontWeight: 600,
                  color: 'var(--ink)',
                }}
              >
                {formatMoney(winningBid, displayCurrency, rates)}
              </span>
            </div>
            <span style={{ fontSize: 11, color: 'var(--ink-3)' }}>
              Hammer price · winning bid
            </span>
          </>
        )}
      </div>

      {canSettle && onSettle && (
        <button
          onClick={onSettle}
          style={{
            marginTop: 12,
            width: '100%',
            padding: 12,
            border: 'none',
            borderRadius: 5,
            background: 'var(--accent)',
            color: 'var(--accent-bg)',
            fontWeight: 700,
            fontSize: 13,
            cursor: 'pointer',
          }}
        >
          Mark settled
        </button>
      )}
    </>
  );
}
