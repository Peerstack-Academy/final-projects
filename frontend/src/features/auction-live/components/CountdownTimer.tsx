import type { AuctionStatus } from '../types/auctionLive.types';
import { useCountdown } from '../hooks/useCountdown';

type CountdownState = ReturnType<typeof useCountdown>;

interface Props {
  countdown: CountdownState;
  status: AuctionStatus;
  scheduledStart: string | null;
}

function pad(n: number) {
  return String(n).padStart(2, '0');
}

function formatDisplay(c: CountdownState): string {
  if (c.isExpired || c.totalMs === 0) return '—';
  if (c.days > 0) return `${c.days}d ${pad(c.hours)}h ${pad(c.minutes)}m`;
  if (c.hours > 0) return `${c.hours}:${pad(c.minutes)}:${pad(c.seconds)}`;
  return `${c.minutes}:${pad(c.seconds)}`;
}

export default function CountdownTimer({ countdown, status }: Props) {
  const isEnded = ['ENDED', 'SETTLED', 'CANCELLED'].includes(status);
  const isScheduled = status === 'SCHEDULED';

  let caption = 'Time remaining';
  let clockInk = 'var(--live)';
  const clockBg = 'var(--surface)';
  let display = formatDisplay(countdown);

  if (isScheduled) {
    caption = 'Opens in';
    clockInk = 'var(--sched)';
  } else if (isEnded) {
    caption =
      status === 'SETTLED' ? 'Settled' : status === 'CANCELLED' ? 'Cancelled' : 'Auction ended';
    clockInk = 'var(--ended)';
    display = '—';
  } else if (!isEnded && !isScheduled && countdown.totalMs < 60_000 && countdown.totalMs > 0) {
    clockInk = 'var(--down)';
  }

  return (
    <div
      style={{
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        padding: '13px 20px',
        background: clockBg,
      }}
    >
      <span
        style={{
          fontSize: 10,
          letterSpacing: '.15em',
          textTransform: 'uppercase',
          fontWeight: 700,
          color: clockInk,
        }}
      >
        {caption}
      </span>
      <span
        style={{
          fontFamily: "'IBM Plex Mono', monospace",
          fontSize: 20,
          fontWeight: 600,
          letterSpacing: '.02em',
          color: clockInk,
        }}
      >
        {display}
      </span>
    </div>
  );
}
