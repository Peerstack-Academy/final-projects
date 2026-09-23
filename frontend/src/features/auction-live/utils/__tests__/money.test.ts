import { describe, it, expect } from 'vitest';
import {
  convertFromUsd,
  formatUsd,
  parseBidInput,
  toUsdNumber,
  moneyFromUsd,
} from '../money';

const USD_RATES = { USD: 1, EUR: 0.916, GBP: 0.785, JPY: 156.8 };

describe('convertFromUsd', () => {
  it('returns the same amount for USD', () => {
    expect(convertFromUsd('1000.00', 'USD', USD_RATES)).toBeCloseTo(1000);
  });

  it('applies EUR rate', () => {
    expect(convertFromUsd('1000.00', 'EUR', USD_RATES)).toBeCloseTo(916);
  });

  it('applies JPY rate', () => {
    expect(convertFromUsd('1000.00', 'JPY', USD_RATES)).toBeCloseTo(156800);
  });

  it('falls back to fallback rates when currency not in rates map', () => {
    const result = convertFromUsd('1000.00', 'GBP', {});
    expect(result).toBeCloseTo(785);
  });

  it('returns 0 for non-numeric amount', () => {
    expect(convertFromUsd('abc', 'USD', USD_RATES)).toBe(0);
  });
});

describe('formatUsd', () => {
  it('formats with USD symbol and no decimals', () => {
    expect(formatUsd('1500.00')).toBe('$1,500');
  });

  it('formats zero', () => {
    expect(formatUsd('0')).toBe('$0');
  });

  it('returns $0 for non-numeric input', () => {
    expect(formatUsd('bad')).toBe('$0');
  });
});

describe('parseBidInput', () => {
  it('returns empty string for blank input', () => {
    expect(parseBidInput('')).toBe('');
    expect(parseBidInput('   ')).toBe('');
  });

  it('normalises integer to two decimal places', () => {
    expect(parseBidInput('1500')).toBe('1500.00');
  });

  it('returns empty string for non-numeric input', () => {
    expect(parseBidInput('abc')).toBe('');
  });
});

describe('toUsdNumber', () => {
  it('parses amount string to float', () => {
    expect(toUsdNumber({ amount: '112500.00', currency: 'USD' })).toBeCloseTo(112500);
  });
});

describe('moneyFromUsd', () => {
  it('creates MoneyDto with USD currency and two decimal places', () => {
    expect(moneyFromUsd(5000)).toEqual({ amount: '5000.00', currency: 'USD' });
  });
});
