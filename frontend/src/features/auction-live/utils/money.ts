import type { MoneyDto } from '../types/auctionLive.types';

const FALLBACK_RATES: Record<string, number> = {
  USD: 1,
  EUR: 0.916,
  GBP: 0.785,
  JPY: 156.8,
};

export function convertFromUsd(amountUsd: string, toCurrency: string, rates: Record<string, number>): number {
  const usd = parseFloat(amountUsd);
  if (isNaN(usd)) return 0;
  const rate = rates[toCurrency] ?? FALLBACK_RATES[toCurrency] ?? 1;
  return usd * rate;
}

export function formatMoney(
  money: MoneyDto,
  displayCurrency: string,
  rates: Record<string, number>,
): string {
  const converted = convertFromUsd(money.amount, displayCurrency, rates);
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: displayCurrency,
    maximumFractionDigits: 0,
  }).format(converted);
}

export function formatMoneyExact(
  money: MoneyDto,
  displayCurrency: string,
  rates: Record<string, number>,
): string {
  const converted = convertFromUsd(money.amount, displayCurrency, rates);
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: displayCurrency,
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  }).format(converted);
}

export function formatUsd(amountUsd: string): string {
  const n = parseFloat(amountUsd);
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
    maximumFractionDigits: 0,
  }).format(isNaN(n) ? 0 : n);
}

export function parseBidInput(raw: string): string {
  const trimmed = raw.trim();
  if (!trimmed) return '';
  const n = parseFloat(trimmed);
  if (isNaN(n)) return '';
  return n.toFixed(2);
}

export function moneyFromUsd(amountUsd: number): MoneyDto {
  return { amount: amountUsd.toFixed(2), currency: 'USD' };
}

export function addMoney(a: MoneyDto, b: MoneyDto): MoneyDto {
  const sum = parseFloat(a.amount) + parseFloat(b.amount);
  return { amount: sum.toFixed(2), currency: a.currency };
}

export function toUsdNumber(money: MoneyDto): number {
  return parseFloat(money.amount);
}
