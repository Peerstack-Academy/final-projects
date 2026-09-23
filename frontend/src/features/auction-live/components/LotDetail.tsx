import type { AuctionDetail } from '../types/auctionLive.types';
import { prettyLabel } from '../utils/time';
import AuctionHeader from './AuctionHeader';
import ImageGallery from './ImageGallery';

interface Props {
  auction: AuctionDetail;
  currentUserId: number | null;
}

export default function LotDetail({ auction, currentUserId }: Props) {
  const { listing } = auction;
  const car = listing.car;
  const isMine = currentUserId !== null && currentUserId === listing.ownerUserId;

  const specRows = [
    { k: 'VIN', v: car.vin },
    { k: 'Make', v: car.make },
    { k: 'Model', v: car.model },
    { k: 'Year', v: String(car.year) },
    { k: 'Mileage', v: car.mileage != null ? car.mileage.toLocaleString() + ' mi' : '—' },
    { k: 'Condition', v: prettyLabel(car.condition) },
    { k: 'Title', v: prettyLabel(car.titleStatus) },
    { k: 'Body', v: car.body },
    { k: 'Transmission', v: prettyLabel(car.transmission) },
    { k: 'Fuel', v: prettyLabel(car.fuel) },
    { k: 'Drivetrain', v: car.drivetrain },
    { k: 'Cylinders', v: car.cylinders != null ? String(car.cylinders) : '—' },
  ];

  const badges = [
    { label: prettyLabel(car.condition) },
    { label: prettyLabel(car.titleStatus) + ' title' },
    { label: car.drivetrain },
    { label: car.color },
  ];

  return (
    <main style={{ flex: 1, minWidth: 0, padding: '28px 34px 60px' }}>
      <AuctionHeader listing={listing} status={auction.status} isMine={isMine} />

      <ImageGallery
        images={listing.images}
        marque={listing.marque}
        lotNumber={listing.lotNumber}
      />

      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          gap: 12,
          marginBottom: 16,
        }}
      >
        <span
          style={{
            fontSize: 11,
            letterSpacing: '.16em',
            textTransform: 'uppercase',
            fontWeight: 700,
            color: 'var(--ink-3)',
          }}
        >
          Vehicle Dossier
        </span>
        <span style={{ flex: 1, height: 1, background: 'var(--line)' }} />
        <span
          style={{
            fontFamily: "'IBM Plex Mono', monospace",
            fontSize: 11,
            color: 'var(--ink-3)',
          }}
        >
          VIN {car.vin}
        </span>
      </div>

      <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8, marginBottom: 22 }}>
        {badges.map((b) => (
          <span
            key={b.label}
            style={{
              padding: '6px 13px',
              border: '1px solid var(--line)',
              borderRadius: 3,
              background: 'var(--surface)',
              fontSize: 12,
              fontWeight: 600,
              color: 'var(--ink-2)',
            }}
          >
            {b.label}
          </span>
        ))}
      </div>

      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(3, 1fr)',
          gap: 1,
          background: 'var(--line)',
          border: '1px solid var(--line)',
          borderRadius: 4,
          overflow: 'hidden',
          marginBottom: 26,
        }}
      >
        {specRows.map((row) => (
          <div
            key={row.k}
            style={{
              background: 'var(--surface)',
              padding: '14px 16px',
              display: 'flex',
              flexDirection: 'column',
              gap: 5,
            }}
          >
            <span
              style={{
                fontSize: 10,
                letterSpacing: '.13em',
                textTransform: 'uppercase',
                fontWeight: 600,
                color: 'var(--ink-3)',
              }}
            >
              {row.k}
            </span>
            <span
              style={{
                fontFamily: "'IBM Plex Mono', monospace",
                fontSize: 14,
                color: 'var(--ink)',
                fontWeight: 500,
              }}
            >
              {row.v}
            </span>
          </div>
        ))}
      </div>

      <p
        style={{
          margin: 0,
          fontSize: 15,
          lineHeight: 1.7,
          color: 'var(--ink-2)',
          maxWidth: '62ch',
        }}
      >
        {listing.description}
      </p>
    </main>
  );
}
