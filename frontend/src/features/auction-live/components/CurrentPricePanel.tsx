import type { MoneyDto, AuctionStatus } from '../types/auctionLive.types';
import { formatMoney, formatUsd } from '../utils/money';
import { useCurrency } from '../context/CurrencyContext';
import CountdownTimer from './CountdownTimer';
import { useCountdown } from '../hooks/useCountdown';

interface Props {
  currentPrice: MoneyDto;
  startPrice: MoneyDto;
  minBidIncrement: MoneyDto;
  bidCount: number;
  status: AuctionStatus;
  endTime: string | null;
  scheduledStart: string | null;
  serverTime: string | null;
  onCountdownExpire?: () => void;
}

export default function CurrentPricePanel({
  currentPrice,
  startPrice,
  minBidIncrement,
  bidCount,
  status,
  endTime,
  scheduledStart,
  serverTime,
  onCountdownExpire,
}: Props) {
  const { displayCurrency, rates } = useCurrency();
  const isScheduled = status === 'SCHEDULED';
  const isEnded = ['ENDED', 'SETTLED', 'CANCELLED'].includes(status);

  const priceCaption = isScheduled
    ? 'Starting price'
    : isEnded
      ? bidCount > 0
        ? 'Hammer price'
        : 'Final price'
      : 'Current bid';

  const displayPrice = isScheduled ? startPrice : currentPrice;
  const priceFormatted = formatMoney(displayPrice, displayCurrency, rates);
  const priceUsd =
    displayCurrency !== 'USD' ? formatUsd(displayPrice.amount) + ' USD' : 'settled in USD';
  const incrementFormatted = formatMoney(minBidIncrement, displayCurrency, rates);

  const countdownEndTime = isScheduled ? scheduledStart : endTime;
  const countdown = useCountdown(countdownEndTime, serverTime, onCountdownExpire);

  return (
    <div
      style={{
        border: '1px solid var(--line)',
        borderRadius: 6,
        overflow: 'hidden',
        boxShadow: '0 1px 2px var(--shadow)',
      }}
    >
      <div
        key={currentPrice.amount}
        className="flash-bg"
        style={{
          padding: '20px 20px 16px',
          background: 'var(--surface-2)',
          borderBottom: '1px solid var(--line)',
        }}
      >
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            marginBottom: 10,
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
            {priceCaption}
          </span>
          <span
            style={{
              fontFamily: "'IBM Plex Mono', monospace",
              fontSize: 11,
              color: 'var(--ink-3)',
            }}
          >
            {bidCount} bids
          </span>
        </div>

        <div
          style={{
            fontFamily: "'IBM Plex Mono', monospace",
            fontSize: 38,
            fontWeight: 600,
            lineHeight: 1,
            letterSpacing: '-.01em',
            color: 'var(--ink)',
          }}
        >
          {priceFormatted}
        </div>

        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            marginTop: 8,
          }}
        >
          <span
            style={{
              fontFamily: "'IBM Plex Mono', monospace",
              fontSize: 12,
              color: 'var(--ink-3)',
            }}
          >
            {priceUsd}
          </span>
          <span
            style={{
              fontFamily: "'IBM Plex Mono', monospace",
              fontSize: 12,
              color: 'var(--ink-3)',
            }}
          >
            min +{incrementFormatted}
          </span>
        </div>
      </div>

      <CountdownTimer countdown={countdown} status={status} scheduledStart={scheduledStart} />
    </div>
  );
}
