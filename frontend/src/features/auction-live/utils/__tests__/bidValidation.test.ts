import { describe, it, expect } from 'vitest';
import {
  validateBidAmount,
  nextMinimumBid,
  bidErrorMessage,
} from '../bidValidation';

const OPTS = { currentUsd: 1000, incrementUsd: 100 };

describe('nextMinimumBid', () => {
  it('returns current + increment as fixed string', () => {
    expect(nextMinimumBid(1000, 100)).toBe('1100.00');
    expect(nextMinimumBid(0, 0)).toBe('0.00');
  });
});

describe('validateBidAmount', () => {
  it('EMPTY on blank input', () => {
    expect(validateBidAmount('', OPTS)).toEqual({ ok: false, reason: 'EMPTY' });
    expect(validateBidAmount('   ', OPTS)).toEqual({ ok: false, reason: 'EMPTY' });
  });

  it('SCIENTIFIC on scientific notation', () => {
    expect(validateBidAmount('1e5', OPTS)).toEqual({ ok: false, reason: 'SCIENTIFIC' });
    expect(validateBidAmount('1E3', OPTS)).toEqual({ ok: false, reason: 'SCIENTIFIC' });
  });

  it('TOO_MANY_DECIMALS on more than 2 decimal places', () => {
    expect(validateBidAmount('1100.001', OPTS)).toEqual({ ok: false, reason: 'TOO_MANY_DECIMALS' });
    expect(validateBidAmount('1100.123', OPTS)).toEqual({ ok: false, reason: 'TOO_MANY_DECIMALS' });
  });

  it('NON_NUMERIC on non-number text', () => {
    expect(validateBidAmount('abc', OPTS)).toEqual({ ok: false, reason: 'NON_NUMERIC' });
  });

  it('NEGATIVE on negative values', () => {
    expect(validateBidAmount('-1', OPTS)).toEqual({ ok: false, reason: 'NEGATIVE' });
  });

  it('ZERO on zero', () => {
    expect(validateBidAmount('0', OPTS)).toEqual({ ok: false, reason: 'ZERO' });
  });

  it('BELOW_MINIMUM when amount < current + increment', () => {
    expect(validateBidAmount('1099.99', OPTS)).toEqual({ ok: false, reason: 'BELOW_MINIMUM' });
    expect(validateBidAmount('500', OPTS)).toEqual({ ok: false, reason: 'BELOW_MINIMUM' });
  });

  it('ABOVE_MAXIMUM when amount exceeds 100M', () => {
    expect(validateBidAmount('100000001', OPTS)).toEqual({ ok: false, reason: 'ABOVE_MAXIMUM' });
  });

  it('ok for exactly minimum', () => {
    expect(validateBidAmount('1100', OPTS)).toEqual({ ok: true });
    expect(validateBidAmount('1100.00', OPTS)).toEqual({ ok: true });
  });

  it('ok for valid mid-range amount', () => {
    expect(validateBidAmount('5000.50', OPTS)).toEqual({ ok: true });
  });

  it('ok for exactly the max', () => {
    expect(validateBidAmount('100000000', OPTS)).toEqual({ ok: true });
  });

  it('respects custom maxUsd', () => {
    expect(validateBidAmount('2000', { ...OPTS, maxUsd: 1500 })).toEqual({
      ok: false,
      reason: 'ABOVE_MAXIMUM',
    });
    expect(validateBidAmount('1200', { ...OPTS, maxUsd: 1500 })).toEqual({ ok: true });
  });
});

describe('bidErrorMessage', () => {
  it('returns readable message for each error code', () => {
    expect(bidErrorMessage('EMPTY', OPTS)).toContain('Enter');
    expect(bidErrorMessage('BELOW_MINIMUM', OPTS)).toContain('1100.00');
    expect(bidErrorMessage('ABOVE_MAXIMUM', OPTS)).toContain('100,000,000');
    expect(bidErrorMessage('SCIENTIFIC', OPTS)).toContain('notation');
    expect(bidErrorMessage('TOO_MANY_DECIMALS', OPTS)).toContain('decimal');
    expect(bidErrorMessage('NEGATIVE', OPTS)).toContain('positive');
    expect(bidErrorMessage('ZERO', OPTS)).toContain('greater than zero');
    expect(bidErrorMessage('NON_NUMERIC', OPTS)).toContain('number');
  });
});
