import { describe, it, expect, vi, beforeEach } from 'vitest';
import { renderHook, act } from '@testing-library/react';
import { useBidForm } from '../useBidForm';
import type { AuctionDetail } from '../../types/auctionLive.types';

vi.mock('../../api/auctionLiveApi', () => ({
  placeBid: vi.fn(),
}));

import { placeBid } from '../../api/auctionLiveApi';
const mockPlaceBid = placeBid as ReturnType<typeof vi.fn>;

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

const VALID_AMOUNT = '115000';

function makeHook(overrides?: Partial<Parameters<typeof useBidForm>[0]>) {
  const onSuccess = vi.fn();
  const onRaceConflict = vi.fn();
  return renderHook(() =>
    useBidForm({ auction: AUCTION, onSuccess, onRaceConflict, ...overrides }),
  );
}

beforeEach(() => {
  mockPlaceBid.mockReset();
  vi.useFakeTimers();
});

describe('useBidForm', () => {
  it('validates input on setAmount — sets error for below-minimum', () => {
    const { result } = makeHook();
    act(() => {
      result.current.setAmount('100');
    });
    expect(result.current.validationError).toBe('BELOW_MINIMUM');
  });

  it('clears error when input is blanked', () => {
    const { result } = makeHook();
    act(() => { result.current.setAmount('100'); });
    act(() => { result.current.setAmount(''); });
    expect(result.current.validationError).toBeNull();
  });

  it('calls onSuccess and resets amount on 200 response', async () => {
    const onSuccess = vi.fn();
    const { result } = renderHook(() =>
      useBidForm({ auction: AUCTION, onSuccess, onRaceConflict: vi.fn() }),
    );
    mockPlaceBid.mockResolvedValueOnce({
      amount: { amount: '115000.00', currency: 'USD' },
      bidderDisplayName: 'Test U.',
      createdAt: new Date().toISOString(),
    });

    act(() => { result.current.setAmount(VALID_AMOUNT); });
    await act(async () => { await result.current.submit(); });

    expect(onSuccess).toHaveBeenCalledOnce();
    expect(result.current.amount).toBe('');
  });

  it('calls onRaceConflict on 409', async () => {
    const onRaceConflict = vi.fn();
    const { result } = renderHook(() =>
      useBidForm({ auction: AUCTION, onSuccess: vi.fn(), onRaceConflict }),
    );
    mockPlaceBid.mockRejectedValueOnce({ status: 409 });

    act(() => { result.current.setAmount(VALID_AMOUNT); });
    await act(async () => { await result.current.submit(); });

    expect(onRaceConflict).toHaveBeenCalledOnce();
  });

  it('starts 10-second cooldown on 429', async () => {
    const { result } = makeHook();
    mockPlaceBid.mockRejectedValueOnce({ status: 429 });

    act(() => { result.current.setAmount(VALID_AMOUNT); });
    await act(async () => { await result.current.submit(); });

    expect(result.current.cooldownSeconds).toBe(10);

    act(() => { vi.advanceTimersByTime(5000); });
    expect(result.current.cooldownSeconds).toBe(5);

    act(() => { vi.advanceTimersByTime(5000); });
    expect(result.current.cooldownSeconds).toBe(0);
  });

  it('sets BELOW_MINIMUM on 422', async () => {
    const { result } = makeHook();
    mockPlaceBid.mockRejectedValueOnce({ status: 422 });

    act(() => { result.current.setAmount(VALID_AMOUNT); });
    await act(async () => { await result.current.submit(); });

    expect(result.current.validationError).toBe('BELOW_MINIMUM');
  });

  it('does not submit when amount is below minimum', async () => {
    const { result } = makeHook();
    act(() => { result.current.setAmount('100'); });
    await act(async () => { await result.current.submit(); });
    expect(mockPlaceBid).not.toHaveBeenCalled();
    expect(result.current.validationError).toBe('BELOW_MINIMUM');
  });

  it('reset clears amount and error', () => {
    const { result } = makeHook();
    act(() => { result.current.setAmount('100'); });
    act(() => { result.current.reset(); });
    expect(result.current.amount).toBe('');
    expect(result.current.validationError).toBeNull();
  });
});
