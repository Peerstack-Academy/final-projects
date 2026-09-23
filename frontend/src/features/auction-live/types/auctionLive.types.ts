export interface MoneyDto {
  amount: string;
  currency: string;
}

export type AuctionStatus =
  | 'LIVE'
  | 'SCHEDULED'
  | 'ENDED'
  | 'SETTLED'
  | 'CANCELLED';

export type BidSource = 'ONLINE' | 'MANUAL' | 'BUY_IT_NOW';

export interface CarSummary {
  vin: string;
  make: string;
  model: string;
  year: number;
  mileage: number | null;
  condition: string;
  titleStatus: string;
  body: string;
  transmission: string;
  fuel: string;
  drivetrain: string;
  cylinders: number | null;
  color: string;
}

export interface ListingImage {
  storageKey: string;
  sortOrder: number;
}

export interface ListingSummary {
  id: number;
  lotNumber: string;
  title: string;
  marque: string;
  description: string;
  ownerUserId: number;
  ownerDisplayName: string;
  images: ListingImage[];
  car: CarSummary;
}

export interface AuctionSummary {
  id: number;
  listing: Pick<ListingSummary, 'id' | 'lotNumber' | 'title' | 'marque'>;
  status: AuctionStatus;
  currentPrice: MoneyDto;
  startPrice: MoneyDto;
  bidCount: number;
  endTime: string;
  scheduledStart: string | null;
}

export interface AuctionDetail {
  id: number;
  listing: ListingSummary;
  status: AuctionStatus;
  currentPrice: MoneyDto;
  startPrice: MoneyDto;
  minBidIncrement: MoneyDto;
  bidCount: number;
  buyItNowEnabled: boolean;
  buyItNowPrice: MoneyDto | null;
  endTime: string;
  scheduledStart: string | null;
  winnerUserId: number | null;
  winnerDisplayName: string | null;
  winningBid: MoneyDto | null;
  serverTime: string;
}

export interface BidItem {
  id: number;
  amount: MoneyDto;
  bidderDisplayName: string;
  source: BidSource;
  createdAt: string;
}

export interface Page<T> {
  content: T[];
  totalElements: number;
  totalPages: number;
  number: number;
  size: number;
  last: boolean;
}

export interface PlaceBidRequest {
  amount: string;
  currency: string;
  source: BidSource;
}

export type AuctionEventType =
  | 'AUCTION_ACTIVATED'
  | 'BID_PLACED'
  | 'BUY_IT_NOW_EXECUTED'
  | 'AUCTION_ENDED';

export interface AuctionActivatedPayload {
  auctionId: number;
  status: AuctionStatus;
  startedAt: string;
}

export interface BidPlacedPayload {
  bidId: number;
  amount: MoneyDto;
  bidderDisplayName: string;
  source: BidSource;
  bidCount: number;
  createdAt: string;
}

export interface BuyItNowExecutedPayload {
  amount: MoneyDto;
  buyerDisplayName: string;
  executedAt: string;
}

export interface AuctionEndedPayload {
  auctionId: number;
  winnerDisplayName: string | null;
  winningBid: MoneyDto | null;
  endedAt: string;
}

export type AuctionEvent =
  | { event: 'AUCTION_ACTIVATED'; auctionId: number; payload: AuctionActivatedPayload }
  | { event: 'BID_PLACED'; auctionId: number; payload: BidPlacedPayload }
  | { event: 'BUY_IT_NOW_EXECUTED'; auctionId: number; payload: BuyItNowExecutedPayload }
  | { event: 'AUCTION_ENDED'; auctionId: number; payload: AuctionEndedPayload };

export type ConnectionState = 'connecting' | 'connected' | 'reconnecting' | 'disconnected';

export type BidError =
  | 'EMPTY'
  | 'NON_NUMERIC'
  | 'NEGATIVE'
  | 'ZERO'
  | 'SCIENTIFIC'
  | 'TOO_MANY_DECIMALS'
  | 'BELOW_MINIMUM'
  | 'ABOVE_MAXIMUM';

export interface ExchangeRates {
  base: string;
  rates: Record<string, number>;
}
