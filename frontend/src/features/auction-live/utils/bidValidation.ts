import type { BidError } from '../types/auctionLive.types';

const MAX_BID_USD = 100_000_000.0;

export function nextMinimumBid(currentUsd: number, incrementUsd: number): string {
  return (currentUsd + incrementUsd).toFixed(2);
}

export function validateBidAmount(
  raw: string,
  opts: { currentUsd: number; incrementUsd: number; maxUsd?: number },
): { ok: boolean; reason?: BidError } {
  const max = opts.maxUsd ?? MAX_BID_USD;

  if (!raw || raw.trim() === '') return { ok: false, reason: 'EMPTY' };

  if (/[eE]/.test(raw)) return { ok: false, reason: 'SCIENTIFIC' };

  const dotIndex = raw.indexOf('.');
  if (dotIndex !== -1 && raw.length - dotIndex - 1 > 2) {
    return { ok: false, reason: 'TOO_MANY_DECIMALS' };
  }

  const n = parseFloat(raw);

  if (isNaN(n)) return { ok: false, reason: 'NON_NUMERIC' };
  if (n < 0) return { ok: false, reason: 'NEGATIVE' };
  if (n === 0) return { ok: false, reason: 'ZERO' };

  const minimum = opts.currentUsd + opts.incrementUsd;
  if (n < minimum - 0.001) return { ok: false, reason: 'BELOW_MINIMUM' };
  if (n > max + 0.001) return { ok: false, reason: 'ABOVE_MAXIMUM' };

  return { ok: true };
}

export function bidErrorMessage(
  error: BidError,
  opts: { currentUsd: number; incrementUsd: number; maxUsd?: number },
): string {
  const max = opts.maxUsd ?? MAX_BID_USD;
  const min = opts.currentUsd + opts.incrementUsd;

  switch (error) {
    case 'EMPTY': return 'Enter a bid amount.';
    case 'NON_NUMERIC': return 'Amount must be a number.';
    case 'NEGATIVE': return 'Amount must be positive.';
    case 'ZERO': return 'Amount must be greater than zero.';
    case 'SCIENTIFIC': return 'Scientific notation is not allowed.';
    case 'TOO_MANY_DECIMALS': return 'At most 2 decimal places allowed.';
    case 'BELOW_MINIMUM': return `Minimum bid is $${min.toFixed(2)}.`;
    case 'ABOVE_MAXIMUM': return `Maximum bid is $${new Intl.NumberFormat('en-US').format(max)}.`;
  }
}
