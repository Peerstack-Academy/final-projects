import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { renderHook, act } from '@testing-library/react';
import { useCountdown } from '../useCountdown';

const NOW = 1_700_000_000_000;
const ONE_MINUTE_MS = 60_000;
const TWO_MINUTES_MS = 120_000;

beforeEach(() => {
  vi.useFakeTimers();
  vi.setSystemTime(NOW);
});

afterEach(() => {
  vi.useRealTimers();
});

function endTimeAt(offsetMs: number) {
  return new Date(NOW + offsetMs).toISOString();
}

describe('useCountdown', () => {
  it('returns correct decomposed time for a future endTime', () => {
    const { result } = renderHook(() =>
      useCountdown(endTimeAt(TWO_MINUTES_MS), null, undefined),
    );
    expect(result.current.minutes).toBe(2);
    expect(result.current.seconds).toBe(0);
    expect(result.current.isExpired).toBe(false);
    expect(result.current.totalMs).toBe(TWO_MINUTES_MS);
  });

  it('decrements each second via interval', () => {
    const { result } = renderHook(() =>
      useCountdown(endTimeAt(ONE_MINUTE_MS), null, undefined),
    );
    expect(result.current.seconds).toBe(0);
    expect(result.current.minutes).toBe(1);

    act(() => {
      vi.advanceTimersByTime(1000);
    });
    expect(result.current.minutes).toBe(0);
    expect(result.current.seconds).toBe(59);
  });

  it('clamps at zero and marks isExpired when time passes', () => {
    const { result } = renderHook(() =>
      useCountdown(endTimeAt(500), null, undefined),
    );

    act(() => {
      vi.advanceTimersByTime(1000);
    });
    expect(result.current.totalMs).toBe(0);
    expect(result.current.isExpired).toBe(true);
  });

  it('fires onExpire exactly once at expiry', () => {
    const onExpire = vi.fn();
    renderHook(() => useCountdown(endTimeAt(500), null, onExpire));

    act(() => {
      vi.advanceTimersByTime(1000);
    });
    expect(onExpire).toHaveBeenCalledTimes(1);

    act(() => {
      vi.advanceTimersByTime(2000);
    });
    expect(onExpire).toHaveBeenCalledTimes(1);
  });

  it('returns zero state for null endTime', () => {
    const { result } = renderHook(() => useCountdown(null, null, undefined));
    expect(result.current.totalMs).toBe(0);
    expect(result.current.days).toBe(0);
    expect(result.current.hours).toBe(0);
    expect(result.current.minutes).toBe(0);
    expect(result.current.seconds).toBe(0);
  });

  it('applies server-time offset', () => {
    const serverTime = new Date(NOW + 30_000).toISOString();
    const { result } = renderHook(() =>
      useCountdown(endTimeAt(ONE_MINUTE_MS), serverTime, undefined),
    );
    expect(result.current.minutes).toBe(0);
    expect(result.current.seconds).toBe(30);
  });
});
