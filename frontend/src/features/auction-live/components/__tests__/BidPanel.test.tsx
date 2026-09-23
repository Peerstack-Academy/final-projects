import { describe, it, expect, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import BidPanel from '../BidPanel';
import type { AuctionDetail } from '../../types/auctionLive.types';
import type { BidFormState } from '../../hooks/useBidForm';

vi.mock('../../context/CurrencyContext', () => ({
  useCurrency: () => ({
    displayCurrency: 'USD',
    rates: { USD: 1, EUR: 0.916, GBP: 0.785, JPY: 156.8 },
  }),
}));

const AUCTION: AuctionDetail = {
  id: 1,
  listing: {
    id: 1,
    lotNumber: '014',
    title: '1967 Shelby GT500',
    marque: 'Shelby',
    description: '',
    ownerUserId: 10,
    ownerDisplayName: 'Marlowe R.',
    images: [],
    car: {
      vin: 'KF7R02C148273A',
      make: 'Shelby',
      model: 'GT500',
      year: 1967,
      mileage: 42150,
      condition: 'RUNS_DRIVES',
      titleStatus: 'CLEAN',
      body: 'Fastback Coupe',
      transmission: 'MANUAL',
      fuel: 'GASOLINE',
      drivetrain: 'RWD',
      cylinders: 8,
      color: 'Nightmist Blue',
    },
  },
  status: 'LIVE',
  currentPrice: { amount: '112500.00', currency: 'USD' },
  startPrice: { amount: '85000.00', currency: 'USD' },
  minBidIncrement: { amount: '2500.00', currency: 'USD' },
  bidCount: 9,
  buyItNowEnabled: false,
  buyItNowPrice: null,
  endTime: new Date(Date.now() + 600_000).toISOString(),
  scheduledStart: null,
  winnerUserId: null,
  winnerDisplayName: null,
  winningBid: null,
  serverTime: new Date().toISOString(),
};

function makeBidForm(overrides: Partial<BidFormState> = {}): BidFormState {
  return {
    amount: '',
    setAmount: vi.fn(),
    validationError: null,
    validationMessage: null,
    isSubmitting: false,
    cooldownSeconds: 0,
    submit: vi.fn(),
    reset: vi.fn(),
    nextMinimum: '115000.00',
    ...overrides,
  };
}

describe('BidPanel', () => {
  it('renders Place Bid button in default state', () => {
    render(<BidPanel auction={AUCTION} bidForm={makeBidForm()} />);
    expect(screen.getByRole('button', { name: 'Place Bid' })).toBeInTheDocument();
  });

  it('disables submit when isSubmitting', () => {
    render(
      <BidPanel
        auction={AUCTION}
        bidForm={makeBidForm({ isSubmitting: true, amount: '115000' })}
      />,
    );
    expect(screen.getByRole('button', { name: 'Placing…' })).toBeDisabled();
  });

  it('disables submit and shows cooldown label when cooldownSeconds > 0', () => {
    render(
      <BidPanel
        auction={AUCTION}
        bidForm={makeBidForm({ cooldownSeconds: 7 })}
      />,
    );
    const btn = screen.getByRole('button', { name: 'Wait 7s' });
    expect(btn).toBeDisabled();
  });

  it('disables submit when validationError is set', () => {
    render(
      <BidPanel
        auction={AUCTION}
        bidForm={makeBidForm({
          validationError: 'BELOW_MINIMUM',
          validationMessage: 'Minimum bid is $115000.00.',
          amount: '100',
        })}
      />,
    );
    expect(screen.getByRole('button', { name: 'Place Bid' })).toBeDisabled();
  });

  it('disables submit when amount is empty', () => {
    render(<BidPanel auction={AUCTION} bidForm={makeBidForm({ amount: '' })} />);
    expect(screen.getByRole('button', { name: 'Place Bid' })).toBeDisabled();
  });

  it('shows validation message when validationMessage is set', () => {
    render(
      <BidPanel
        auction={AUCTION}
        bidForm={makeBidForm({
          validationError: 'BELOW_MINIMUM',
          validationMessage: 'Minimum bid is $115000.00.',
        })}
      />,
    );
    expect(screen.getByText('Minimum bid is $115000.00.')).toBeInTheDocument();
  });

  it('enables submit when amount is valid and no errors', () => {
    render(
      <BidPanel
        auction={AUCTION}
        bidForm={makeBidForm({ amount: '115000', validationError: null })}
      />,
    );
    expect(screen.getByRole('button', { name: 'Place Bid' })).not.toBeDisabled();
  });
});
