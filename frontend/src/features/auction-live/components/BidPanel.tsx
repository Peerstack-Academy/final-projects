import type { AuctionDetail } from '../types/auctionLive.types';
import type { BidFormState } from '../hooks/useBidForm';
import { formatMoney, toUsdNumber } from '../utils/money';
import { useCurrency } from '../context/CurrencyContext';

interface Props {
  auction: AuctionDetail;
  bidForm: BidFormState;
}

export default function BidPanel({ auction, bidForm }: Props) {
  const { displayCurrency, rates } = useCurrency();
  const currentUsd = toUsdNumber(auction.currentPrice);
  const incrementUsd = toUsdNumber(auction.minBidIncrement);

  const quickAmounts = [1, 2, 5].map((n) => {
    const amtUsd = currentUsd + incrementUsd * n;
    const money = { amount: amtUsd.toFixed(2), currency: 'USD' };
    return {
      top: `+${formatMoney({ amount: (incrementUsd * n).toFixed(2), currency: 'USD' }, displayCurrency, rates)}`,
      sub: formatMoney(money, displayCurrency, rates),
      amtUsd,
    };
  });

  const disableSubmit =
    bidForm.isSubmitting ||
    bidForm.cooldownSeconds > 0 ||
    !!bidForm.validationError ||
    !bidForm.amount;

  function handleKeyDown(e: React.KeyboardEvent<HTMLInputElement>) {
    if (e.key === '-' || e.key === 'e' || e.key === 'E' || e.key === '+') {
      e.preventDefault();
    }
  }

  function handlePaste(e: React.ClipboardEvent<HTMLInputElement>) {
    const text = e.clipboardData.getData('text');
    if (!/^\d*\.?\d{0,2}$/.test(text)) e.preventDefault();
  }

  function handleQuickBid(amtUsd: number) {
    bidForm.setAmount(amtUsd.toFixed(2));
    setTimeout(() => bidForm.submit(), 0);
  }

  const minNext = bidForm.nextMinimum;

  return (
    <div style={{ marginTop: 16 }}>
      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(3, 1fr)',
          gap: 8,
          marginBottom: 10,
        }}
      >
        {quickAmounts.map((q, i) => (
          <button
            key={i}
            onClick={() => handleQuickBid(q.amtUsd)}
            disabled={bidForm.isSubmitting || bidForm.cooldownSeconds > 0}
            style={{
              display: 'flex',
              flexDirection: 'column',
              gap: 3,
              padding: '11px 6px',
              border: '1px solid var(--line)',
              borderRadius: 5,
              background: 'var(--surface)',
              cursor: 'pointer',
              opacity: bidForm.isSubmitting || bidForm.cooldownSeconds > 0 ? 0.5 : 1,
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
              {q.top}
            </span>
            <span
              style={{
                fontFamily: "'IBM Plex Mono', monospace",
                fontSize: 10,
                color: 'var(--ink-3)',
              }}
            >
              {q.sub}
            </span>
          </button>
        ))}
      </div>

      <div style={{ display: 'flex', gap: 8 }}>
        <div
          style={{
            flex: 1,
            display: 'flex',
            alignItems: 'center',
            gap: 6,
            padding: '0 12px',
            border: `1px solid ${bidForm.validationError ? 'var(--down)' : 'var(--line)'}`,
            borderRadius: 5,
            background: 'var(--surface)',
          }}
        >
          <span
            style={{
              fontFamily: "'IBM Plex Mono', monospace",
              fontSize: 13,
              color: 'var(--ink-3)',
            }}
          >
            $
          </span>
          <input
            type="number"
            inputMode="decimal"
            value={bidForm.amount}
            onChange={(e) => bidForm.setAmount(e.target.value)}
            onKeyDown={handleKeyDown}
            onPaste={handlePaste}
            placeholder={minNext}
            min={minNext}
            step={auction.minBidIncrement.amount}
            disabled={bidForm.isSubmitting || bidForm.cooldownSeconds > 0}
            style={{
              width: '100%',
              border: 'none',
              outline: 'none',
              background: 'transparent',
              padding: '12px 0',
              fontFamily: "'IBM Plex Mono', monospace",
              fontSize: 15,
              color: 'var(--ink)',
            }}
          />
        </div>
        <button
          onClick={bidForm.submit}
          disabled={disableSubmit}
          style={{
            padding: '0 22px',
            border: 'none',
            borderRadius: 5,
            background: disableSubmit ? 'var(--line)' : 'var(--accent)',
            color: disableSubmit ? 'var(--ink-3)' : 'var(--accent-bg)',
            fontWeight: 700,
            fontSize: 14,
            letterSpacing: '.02em',
            cursor: disableSubmit ? 'not-allowed' : 'pointer',
            transition: 'background 0.15s',
            whiteSpace: 'nowrap',
          }}
        >
          {bidForm.isSubmitting
            ? 'Placing…'
            : bidForm.cooldownSeconds > 0
              ? `Wait ${bidForm.cooldownSeconds}s`
              : 'Place Bid'}
        </button>
      </div>

      {bidForm.validationMessage && (
        <p
          style={{
            margin: '6px 2px 0',
            fontSize: 11,
            color: 'var(--down)',
          }}
        >
          {bidForm.validationMessage}
        </p>
      )}
    </div>
  );
}
