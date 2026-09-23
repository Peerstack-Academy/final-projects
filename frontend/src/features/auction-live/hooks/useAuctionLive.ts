import { useCallback, useState } from 'react';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { getAuction } from '../api/auctionLiveApi';
import { useCurrency } from '../context/CurrencyContext';
import type { AuctionDetail, AuctionEvent } from '../types/auctionLive.types';

export function useAuctionLive(auctionId: string) {
  const { displayCurrency } = useCurrency();
  const queryClient = useQueryClient();
  const queryKey = ['auction', auctionId, displayCurrency] as const;

  const { data: auction, isLoading, error, refetch } = useQuery({
    queryKey: [...queryKey],
    queryFn: () => getAuction(auctionId, displayCurrency),
    enabled: !!auctionId,
    refetchOnWindowFocus: true,
  });

  const [localOverride, setLocalOverride] = useState<Partial<AuctionDetail> | null>(null);

  const mergeEvent = useCallback(
    (ev: AuctionEvent) => {
      queryClient.setQueryData<AuctionDetail>(['auction', auctionId, displayCurrency], (prev) => {
        if (!prev) return prev;

        if (ev.event === 'BID_PLACED') {
          return {
            ...prev,
            currentPrice: ev.payload.amount,
            bidCount: ev.payload.bidCount,
          };
        }

        if (ev.event === 'BUY_IT_NOW_EXECUTED') {
          return {
            ...prev,
            status: 'ENDED',
            currentPrice: ev.payload.amount,
            winnerDisplayName: ev.payload.buyerDisplayName,
            winningBid: ev.payload.amount,
          };
        }

        if (ev.event === 'AUCTION_ENDED') {
          return {
            ...prev,
            status: 'ENDED',
            winnerDisplayName: ev.payload.winnerDisplayName,
            winningBid: ev.payload.winningBid,
          };
        }

        if (ev.event === 'AUCTION_ACTIVATED') {
          return { ...prev, status: 'LIVE' };
        }

        return prev;
      });

      setLocalOverride(null);
    },
    [queryClient, auctionId, displayCurrency],
  );

  const effective = auction
    ? localOverride
      ? { ...auction, ...localOverride }
      : auction
    : null;

  const isLive = effective?.status === 'LIVE';
  const isEnded =
    effective?.status === 'ENDED' ||
    effective?.status === 'SETTLED' ||
    effective?.status === 'CANCELLED';
  const isScheduled = effective?.status === 'SCHEDULED';
  const canBuyItNow =
    !!(effective?.buyItNowEnabled) && effective?.bidCount === 0 && isLive;

  function setOptimisticEnded() {
    setLocalOverride({ status: 'ENDED' });
  }

  return {
    auction: effective,
    isLoading,
    error,
    refetch,
    mergeEvent,
    isLive,
    isEnded,
    isScheduled,
    canBuyItNow,
    setOptimisticEnded,
  };
}
