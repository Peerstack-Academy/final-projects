import type { AuctionDetail, BidItem } from '../types/auctionLive.types';
import type { BidFormState } from '../hooks/useBidForm';
import CurrentPricePanel from './CurrentPricePanel';
import BidPanel from './BidPanel';
import BuyItNowButton from './BuyItNowButton';
import WinnerBanner from './WinnerBanner';
import BidHistoryList from './BidHistoryList';

interface Props {
  auction: AuctionDetail;
  bidForm: BidFormState;
  canBuyItNow: boolean;
  isLive: boolean;
  isEnded: boolean;
  isScheduled: boolean;
  isMine: boolean;
  currentUserId: number | null;
  onCountdownExpire: () => void;
  onBuyItNow: () => Promise<void>;
  buyItNowPending: boolean;
  onSettle: () => void;
  canSettle: boolean;
  liveItems: BidItem[];
  now: number;
}

export default function BiddingTerminal({
  auction,
  bidForm,
  canBuyItNow,
  isLive,
  isEnded,
  isScheduled,
  isMine,
  currentUserId,
  onCountdownExpire,
  onBuyItNow,
  buyItNowPending,
  onSettle,
  canSettle,
  liveItems,
  now,
}: Props) {
  const showBidding = isLive && !isMine;
  const isWinner =
    auction.winnerUserId !== null && currentUserId !== null
      ? auction.winnerUserId === currentUserId
      : false;

  return (
    <aside
      style={{
        width: 386,
        flexShrink: 0,
        borderLeft: '1px solid var(--line)',
        background: 'var(--surface)',
      }}
    >
      <div
        style={{
          position: 'sticky',
          top: 65,
          maxHeight: 'calc(100vh - 65px)',
          overflowY: 'auto',
          padding: '22px 22px 30px',
        }}
      >
        <CurrentPricePanel
          currentPrice={auction.currentPrice}
          startPrice={auction.startPrice}
          minBidIncrement={auction.minBidIncrement}
          bidCount={auction.bidCount}
          status={auction.status}
          endTime={auction.endTime}
          scheduledStart={auction.scheduledStart}
          serverTime={auction.serverTime}
          onCountdownExpire={onCountdownExpire}
        />

        {showBidding && (
          <>
            <BidPanel auction={auction} bidForm={bidForm} />
            <BuyItNowButton
              canBuyItNow={canBuyItNow}
              price={auction.buyItNowPrice!}
              onBuy={onBuyItNow}
              pending={buyItNowPending}
            />
          </>
        )}

        {isLive && isMine && (
          <div
            style={{
              marginTop: 16,
              padding: 16,
              border: '1px solid var(--line)',
              borderRadius: 6,
              background: 'var(--surface-2)',
            }}
          >
            <div
              style={{
                fontSize: 13,
                fontWeight: 700,
                color: 'var(--ink)',
                marginBottom: 4,
              }}
            >
              Bidding disabled
            </div>
            <div style={{ fontSize: 13, lineHeight: 1.5, color: 'var(--ink-2)' }}>
              You consigned this lot.{' '}
              <span
                style={{
                  fontFamily: "'IBM Plex Mono', monospace",
                  fontSize: 12,
                  color: 'var(--down)',
                }}
              >
                SelfBiddingException · 422
              </span>{' '}
              — owners can't bid on their own listings.
            </div>
          </div>
        )}

        {isScheduled && (
          <div
            style={{
              marginTop: 16,
              padding: 16,
              border: '1px solid var(--line)',
              borderRadius: 6,
              background: 'var(--surface-2)',
            }}
          >
            <div
              style={{
                fontSize: 13,
                fontWeight: 700,
                color: 'var(--ink)',
                marginBottom: 4,
              }}
            >
              Bidding opens soon
            </div>
            <div style={{ fontSize: 13, lineHeight: 1.5, color: 'var(--ink-2)' }}>
              This lot activates automatically — watch for the{' '}
              <span style={{ fontWeight: 600, color: 'var(--accent)' }}>
                AUCTION_ACTIVATED
              </span>{' '}
              broadcast.
            </div>
          </div>
        )}

        {isEnded && (
          <WinnerBanner
            status={auction.status}
            winnerDisplayName={auction.winnerDisplayName}
            winningBid={auction.winningBid}
            isCurrentUserWinner={isWinner}
            onSettle={onSettle}
            canSettle={canSettle}
          />
        )}

        <BidHistoryList
          auctionId={String(auction.id)}
          liveItems={liveItems}
          now={now}
        />
      </div>
    </aside>
  );
}
