import { http } from '@/shared/api/httpClient';
import type {
  AuctionDetail,
  AuctionSummary,
  BidItem,
  Page,
  PlaceBidRequest,
} from '../types/auctionLive.types';

export function getAuction(auctionId: string, currency?: string): Promise<AuctionDetail> {
  return http.get<AuctionDetail>(`/auctions/${auctionId}`, { currency });
}

export function getTodaySaleroom(currency?: string): Promise<AuctionSummary[]> {
  return http.get<AuctionSummary[]>('/auctions/saleroom/today', { currency });
}

export function getBids(
  auctionId: string,
  page: number,
  size: number,
  currency?: string,
): Promise<Page<BidItem>> {
  return http.get<Page<BidItem>>(
    `/auctions/${auctionId}/bids?page=${page}&size=${Math.min(size, 50)}`,
    { currency },
  );
}

export function placeBid(auctionId: string, body: PlaceBidRequest): Promise<BidItem> {
  return http.post<BidItem>(`/auctions/${auctionId}/bids`, body);
}

export function buyItNow(auctionId: string): Promise<AuctionDetail> {
  return http.post<AuctionDetail>(`/auctions/${auctionId}/buy-it-now`, {});
}
