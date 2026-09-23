import { useState } from 'react';
import type { MoneyDto } from '../types/auctionLive.types';
import { formatMoney } from '../utils/money';
import { useCurrency } from '../context/CurrencyContext';

interface Props {
  canBuyItNow: boolean;
  price: MoneyDto;
  onBuy: () => Promise<void>;
  pending: boolean;
}

export default function BuyItNowButton({ canBuyItNow, price, onBuy, pending }: Props) {
  const { displayCurrency, rates } = useCurrency();
  const [confirming, setConfirming] = useState(false);

  if (!canBuyItNow) return null;

  const priceFormatted = formatMoney(price, displayCurrency, rates);

  function handleClick() {
    if (!confirming) {
      setConfirming(true);
      return;
    }
    setConfirming(false);
    onBuy();
  }

  return (
    <>
      <div
        style={{
          marginTop: 12,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          gap: 12,
          padding: '14px 16px',
          border: '1px dashed var(--accent)',
          borderRadius: 6,
          background: 'var(--accent-bg)',
        }}
      >
        <div style={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
          <span
            style={{
              fontSize: 10,
              letterSpacing: '.13em',
              textTransform: 'uppercase',
              fontWeight: 700,
              color: 'var(--accent)',
            }}
          >
            Buy It Now
          </span>
          <span
            style={{
              fontFamily: "'IBM Plex Mono', monospace",
              fontSize: 18,
              fontWeight: 600,
              color: 'var(--ink)',
            }}
          >
            {priceFormatted}
          </span>
        </div>
        <button
          onClick={handleClick}
          disabled={pending}
          style={{
            padding: '11px 18px',
            border: '1px solid var(--accent)',
            borderRadius: 5,
            background: confirming ? 'var(--accent)' : 'transparent',
            color: confirming ? 'var(--accent-bg)' : 'var(--accent)',
            fontWeight: 700,
            fontSize: 13,
            cursor: pending ? 'not-allowed' : 'pointer',
            opacity: pending ? 0.6 : 1,
            transition: 'all 0.15s',
          }}
        >
          {pending ? 'Processing…' : confirming ? 'Confirm' : 'Buy now'}
        </button>
      </div>
      <p style={{ margin: '7px 2px 0', fontSize: 11, color: 'var(--ink-3)' }}>
        {confirming
          ? 'Click Confirm to complete your purchase.'
          : 'Available only until the first bid lands.'}
      </p>
    </>
  );
}
