import { useCallback, useState, useEffect, useRef } from 'react';
import { useParams, Navigate } from 'react-router-dom';
import { useAuctionLive } from './hooks/useAuctionLive';
import { useAuctionSocket } from './hooks/useAuctionSocket';
import { useBidForm } from './hooks/useBidForm';
import { useToast } from '@/shared/context/ToastContext';
import { useTheme } from './context/ThemeContext';
import { useCurrentUser } from '@/shared/hooks/useCurrentUser';
import { buyItNow } from './api/auctionLiveApi';
import type { AuctionEvent, BidItem } from './types/auctionLive.types';
import SalroomHeader from './components/SalroomHeader';
import LotRail from './components/LotRail';
import LotDetail from './components/LotDetail';
import BiddingTerminal from './components/BiddingTerminal';

export default function AuctionLivePage() {
  const { auctionId } = useParams<{ auctionId: string }>();
  const { vars } = useTheme();
  const { push } = useToast();
  const { userId: currentUserId } = useCurrentUser();

  const [now, setNow] = useState(Date.now());
  useEffect(() => {
    const id = setInterval(() => setNow(Date.now()), 1000);
    return () => clearInterval(id);
  }, []);

  const [liveItems, setLiveItems] = useState<BidItem[]>([]);
  const [buyItNowPending, setBuyItNowPending] = useState(false);
  const myBidIdsRef = useRef<Set<number>>(new Set());

  const {
    auction,
    isLoading,
    error,
    refetch,
    mergeEvent,
    isLive,
    isEnded,
    isScheduled,
    canBuyItNow,
    setOptimisticEnded,
  } = useAuctionLive(auctionId ?? '');

  const handleEvent = useCallback(
    (ev: AuctionEvent) => {
      mergeEvent(ev);

      if (ev.event === 'BID_PLACED') {
        const isMyBid = myBidIdsRef.current.has(ev.payload.bidId);
        if (!isMyBid) {
          push('placed', 'New bid', `${ev.payload.bidderDisplayName} · ${ev.payload.amount.amount}`);
        }
        const item: BidItem = {
          id: ev.payload.bidId,
          amount: ev.payload.amount,
          bidderDisplayName: ev.payload.bidderDisplayName,
          source: ev.payload.source,
          createdAt: ev.payload.createdAt,
        };
        setLiveItems((prev) => [item, ...prev].slice(0, 50));
      }

      if (ev.event === 'BUY_IT_NOW_EXECUTED') {
        push('placed', 'Buy It Now executed', `${ev.payload.buyerDisplayName} · ${ev.payload.amount.amount}`);
      }

      if (ev.event === 'AUCTION_ENDED') {
        push('ended', 'Auction ended', ev.payload.winnerDisplayName ? `Won by ${ev.payload.winnerDisplayName}` : 'No bids');
      }

      if (ev.event === 'AUCTION_ACTIVATED') {
        push('activated', 'Auction live', `LOT started`);
      }
    },
    [mergeEvent, push],
  );

  const { connectionState, reconnect } = useAuctionSocket(auctionId ?? '', {
    onEvent: handleEvent,
  });

  const bidForm = useBidForm({
    auction,
    onSuccess: (bid) => {
      push('placed', 'Bid placed', bid.amount);
    },
    onRaceConflict: () => {
      push('conflict', 'Outbid', 'Auction state changed — refresh and try again.');
      refetch();
    },
  });

  async function handleBuyItNow() {
    if (!auctionId) return;
    setBuyItNowPending(true);
    try {
      await buyItNow(auctionId);
      push('placed', 'Buy It Now executed', 'Purchase complete.');
      refetch();
    } catch {
      push('error', 'Buy It Now failed', 'Please try again.');
    } finally {
      setBuyItNowPending(false);
    }
  }

  function handleCountdownExpire() {
    setOptimisticEnded();
    setTimeout(() => refetch(), 2000);
  }

  function handleSettle() {
    push('placed', 'Settled', 'Auction marked settled.');
    refetch();
  }

  if (!auctionId) return <Navigate to="/" replace />;

  const rootStyle: React.CSSProperties = {
    ...(vars as React.CSSProperties),
    minHeight: '100vh',
    background: 'var(--paper)',
    color: 'var(--ink)',
    fontFamily: "'Hanken Grotesk', system-ui, sans-serif",
    WebkitFontSmoothing: 'antialiased',
  };

  if (isLoading) {
    return (
      <div style={rootStyle}>
        <SalroomHeader connectionState={connectionState} onReconnect={reconnect} />
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            height: 'calc(100vh - 65px)',
            color: 'var(--ink-3)',
            fontFamily: "'IBM Plex Mono', monospace",
            fontSize: 13,
          }}
        >
          Loading auction…
        </div>
      </div>
    );
  }

  if (error || !auction) {
    const is404 = (error as { status?: number })?.status === 404;
    return (
      <div style={rootStyle}>
        <SalroomHeader connectionState={connectionState} onReconnect={reconnect} />
        <div
          style={{
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
            height: 'calc(100vh - 65px)',
            gap: 12,
            color: 'var(--ink-3)',
          }}
        >
          <span
            style={{
              fontFamily: "'IBM Plex Mono', monospace",
              fontSize: 13,
              color: 'var(--down)',
            }}
          >
            {is404 ? '404 — Auction not found' : 'Failed to load auction'}
          </span>
          {!is404 && (
            <button
              onClick={() => refetch()}
              style={{
                padding: '8px 20px',
                border: '1px solid var(--line)',
                borderRadius: 5,
                background: 'transparent',
                color: 'var(--ink-2)',
                fontSize: 13,
                cursor: 'pointer',
              }}
            >
              Retry
            </button>
          )}
        </div>
      </div>
    );
  }

  return (
    <div style={rootStyle}>
      <SalroomHeader connectionState={connectionState} onReconnect={reconnect} />

      <div
        style={{
          display: 'flex',
          alignItems: 'stretch',
          maxWidth: 1540,
          margin: '0 auto',
        }}
      >
        <LotRail selectedAuctionId={auctionId} now={now} />

        <LotDetail auction={auction} currentUserId={currentUserId} />

        <BiddingTerminal
          auction={auction}
          bidForm={bidForm}
          canBuyItNow={canBuyItNow}
          isLive={isLive}
          isEnded={isEnded}
          isScheduled={isScheduled}
          isMine={isLive && currentUserId !== null && currentUserId === auction.listing.ownerUserId}
          currentUserId={currentUserId}
          onCountdownExpire={handleCountdownExpire}
          onBuyItNow={handleBuyItNow}
          buyItNowPending={buyItNowPending}
          onSettle={handleSettle}
          canSettle={isEnded && auction.status === 'ENDED'}
          liveItems={liveItems}
          now={now}
        />
      </div>
    </div>
  );
}
