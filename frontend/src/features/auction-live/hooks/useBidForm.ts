import { useCallback, useRef, useState } from 'react';
import { placeBid } from '../api/auctionLiveApi';
import { validateBidAmount, nextMinimumBid, bidErrorMessage } from '../utils/bidValidation';
import { toUsdNumber } from '../utils/money';
import type { AuctionDetail, BidError } from '../types/auctionLive.types';

interface UseBidFormOptions {
  auction: AuctionDetail | null;
  onSuccess: (bid: { amount: string; bidderDisplayName: string; createdAt: string }) => void;
  onRaceConflict: () => void;
}

export interface BidFormState {
  amount: string;
  setAmount: (v: string) => void;
  validationError: BidError | null;
  validationMessage: string | null;
  isSubmitting: boolean;
  cooldownSeconds: number;
  submit: () => Promise<void>;
  reset: () => void;
  nextMinimum: string;
}

export function useBidForm({ auction, onSuccess, onRaceConflict }: UseBidFormOptions): BidFormState {
  const [amount, setAmountRaw] = useState('');
  const [validationError, setValidationError] = useState<BidError | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [cooldownSeconds, setCooldownSeconds] = useState(0);
  const inFlightRef = useRef(false);

  const currentUsd = toUsdNumber(auction?.currentPrice ?? { amount: '0', currency: 'USD' });
  const incrementUsd = toUsdNumber(auction?.minBidIncrement ?? { amount: '0', currency: 'USD' });
  const nextMin = nextMinimumBid(currentUsd, incrementUsd);

  const setAmount = useCallback(
    (v: string) => {
      setAmountRaw(v);
      if (!v.trim()) {
        setValidationError(null);
        return;
      }
      const result = validateBidAmount(v, { currentUsd, incrementUsd });
      setValidationError(result.ok ? null : (result.reason ?? null));
    },
    [currentUsd, incrementUsd],
  );

  const reset = useCallback(() => {
    setAmountRaw('');
    setValidationError(null);
  }, []);

  const submit = useCallback(async () => {
    if (!auction || inFlightRef.current) return;

    const validation = validateBidAmount(amount, { currentUsd, incrementUsd });
    if (!validation.ok) {
      setValidationError(validation.reason ?? 'EMPTY');
      return;
    }

    inFlightRef.current = true;
    setIsSubmitting(true);
    setValidationError(null);

    try {
      const bid = await placeBid(String(auction.id), {
        amount: parseFloat(amount).toFixed(2),
        currency: 'USD',
        source: 'ONLINE',
      });

      reset();
      onSuccess({
        amount: bid.amount.amount,
        bidderDisplayName: bid.bidderDisplayName,
        createdAt: bid.createdAt,
      });
    } catch (err: unknown) {
      const status = (err as { status?: number }).status;

      if (status === 409) {
        onRaceConflict();
      } else if (status === 429) {
        startCooldown(10);
      } else if (status === 422) {
        setValidationError('BELOW_MINIMUM');
      } else {
        setValidationError('EMPTY');
      }
    } finally {
      inFlightRef.current = false;
      setIsSubmitting(false);
    }
  }, [auction, amount, currentUsd, incrementUsd, reset, onSuccess, onRaceConflict]);

  function startCooldown(seconds: number) {
    setCooldownSeconds(seconds);
    const id = setInterval(() => {
      setCooldownSeconds((prev) => {
        if (prev <= 1) {
          clearInterval(id);
          return 0;
        }
        return prev - 1;
      });
    }, 1000);
  }

  const validationMessage =
    validationError
      ? bidErrorMessage(validationError, { currentUsd, incrementUsd })
      : null;

  return {
    amount,
    setAmount,
    validationError,
    validationMessage,
    isSubmitting,
    cooldownSeconds,
    submit,
    reset,
    nextMinimum: nextMin,
  };
}
