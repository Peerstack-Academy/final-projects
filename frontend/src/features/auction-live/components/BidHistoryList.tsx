import { useState, useEffect } from 'react';
import type { BidItem } from '../types/auctionLive.types';
import { formatMoney } from '../utils/money';
import { formatRelative } from '../utils/time';
import { useCurrency } from '../context/CurrencyContext';
import { getBids } from '../api/auctionLiveApi';

interface Props {
  auctionId: string;
  liveItems: BidItem[];
  now: number;
}

const TAG_STYLE: Record<string, { bg: string; ink: string; label: string }> = {
  ONLINE: { bg: 'var(--live-bg)', ink: 'var(--live)', label: 'BID' },
  BUY_IT_NOW: { bg: 'var(--accent-bg)', ink: 'var(--accent)', label: 'BIN' },
  MANUAL: { bg: 'var(--ended-bg)', ink: 'var(--ink-2)', label: 'FLOOR' },
};

export default function BidHistoryList({ auctionId, liveItems, now }: Props) {
  const { displayCurrency, rates } = useCurrency();
  const [page, setPage] = useState(0);
  const [items, setItems] = useState<BidItem[]>([]);
  const [hasMore, setHasMore] = useState(false);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    getBids(auctionId, 0, 20, displayCurrency)
      .then((res) => {
        if (cancelled) return;
        setItems(res.content);
        setHasMore(!res.last);
        setPage(0);
      })
      .catch(() => {})
      .finally(() => { if (!cancelled) setLoading(false); });
    return () => { cancelled = true; };
  }, [auctionId, displayCurrency]);

  useEffect(() => {
    if (liveItems.length === 0) return;
    setItems((prev) => {
      const existingIds = new Set(prev.map((b) => b.id));
      const newOnes = liveItems.filter((b) => !existingIds.has(b.id));
      return [...newOnes, ...prev];
    });
  }, [liveItems]);

  function loadMore() {
    const nextPage = page + 1;
    setLoading(true);
    getBids(auctionId, nextPage, 20, displayCurrency)
      .then((res) => {
        setItems((prev) => {
          const existingIds = new Set(prev.map((b) => b.id));
          return [...prev, ...res.content.filter((b) => !existingIds.has(b.id))];
        });
        setHasMore(!res.last);
        setPage(nextPage);
      })
      .catch(() => {})
      .finally(() => setLoading(false));
  }

  const allItems = items;

  return (
    <div style={{ marginTop: 22 }}>
      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          gap: 9,
          marginBottom: 12,
        }}
      >
        <span
          style={{
            fontSize: 10,
            letterSpacing: '.15em',
            textTransform: 'uppercase',
            fontWeight: 700,
            color: 'var(--ink-3)',
          }}
        >
          Live activity
        </span>
        <span
          className="pulse-dot"
          style={{
            width: 6,
            height: 6,
            borderRadius: '50%',
            background: 'var(--live)',
          }}
        />
        <span style={{ flex: 1, height: 1, background: 'var(--line)' }} />
        <span
          style={{
            fontFamily: "'IBM Plex Mono', monospace",
            fontSize: 10,
            color: 'var(--ink-3)',
          }}
        >
          /topic/auctions/{auctionId}
        </span>
      </div>

      {allItems.length === 0 && !loading ? (
        <div
          style={{
            padding: 18,
            textAlign: 'center',
            fontSize: 12,
            color: 'var(--ink-3)',
            border: '1px dashed var(--line)',
            borderRadius: 5,
          }}
        >
          No activity yet.
        </div>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: 7 }}>
          {allItems.map((bid, idx) => {
            const tag = TAG_STYLE[bid.source] ?? TAG_STYLE['ONLINE'];
            return (
              <div
                key={bid.id}
                className={idx < liveItems.length ? 'slide-in' : undefined}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: 10,
                  padding: '9px 11px',
                  border: '1px solid var(--line)',
                  borderRadius: 5,
                  background: 'var(--surface)',
                }}
              >
                <span
                  style={{
                    flexShrink: 0,
                    padding: '3px 7px',
                    borderRadius: 3,
                    fontFamily: "'IBM Plex Mono', monospace",
                    fontSize: 9,
                    fontWeight: 600,
                    letterSpacing: '.04em',
                    background: tag.bg,
                    color: tag.ink,
                  }}
                >
                  {tag.label}
                </span>
                <span
                  style={{
                    flex: 1,
                    fontSize: 12,
                    color: 'var(--ink-2)',
                    lineHeight: 1.3,
                  }}
                >
                  {bid.bidderDisplayName} ·{' '}
                  {formatMoney(bid.amount, displayCurrency, rates)}
                </span>
                <span
                  style={{
                    flexShrink: 0,
                    fontFamily: "'IBM Plex Mono', monospace",
                    fontSize: 10,
                    color: 'var(--ink-3)',
                  }}
                >
                  {formatRelative(bid.createdAt, now)}
                </span>
              </div>
            );
          })}
        </div>
      )}

      {hasMore && (
        <button
          onClick={loadMore}
          disabled={loading}
          style={{
            marginTop: 10,
            width: '100%',
            padding: '9px 0',
            border: '1px solid var(--line)',
            borderRadius: 5,
            background: 'transparent',
            color: 'var(--ink-3)',
            fontSize: 12,
            cursor: loading ? 'not-allowed' : 'pointer',
          }}
        >
          {loading ? 'Loading…' : 'Load more'}
        </button>
      )}
    </div>
  );
}
