import { useState } from 'react';
import type { ListingImage } from '../types/auctionLive.types';

interface Props {
  images: ListingImage[];
  marque: string;
  lotNumber: string;
}

const MAX_IMAGES = 20;

export default function ImageGallery({ images, marque, lotNumber }: Props) {
  const sorted = images.slice(0, MAX_IMAGES).sort((a, b) => a.sortOrder - b.sortOrder);
  const [selected, setSelected] = useState(0);

  const thumbs = sorted.length > 0 ? sorted : null;
  const hasImages = sorted.length > 0;

  const mainSrc = hasImages
    ? `/api/v1/images/${sorted[selected]?.storageKey}`
    : null;

  return (
    <>
      <div
        style={{
          marginBottom: 14,
          aspectRatio: '16/9',
          border: '1px solid var(--line)',
          borderRadius: 4,
          background: 'var(--surface-2)',
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center',
          gap: 14,
          position: 'relative',
          overflow: 'hidden',
        }}
      >
        {mainSrc ? (
          <img
            src={mainSrc}
            alt={`${marque} main`}
            loading="lazy"
            style={{ width: '100%', height: '100%', objectFit: 'cover' }}
          />
        ) : (
          <>
            <span
              style={{
                fontSize: 10,
                letterSpacing: '.22em',
                textTransform: 'uppercase',
                color: 'var(--ink-3)',
              }}
            >
              Catalogue image
            </span>
            <span
              style={{
                fontFamily: "'Spectral', serif",
                fontStyle: 'italic',
                fontSize: 30,
                fontWeight: 400,
                letterSpacing: '.01em',
                color: 'var(--ink)',
                opacity: 0.4,
                textAlign: 'center',
                lineHeight: 1.1,
                padding: '0 28px',
              }}
            >
              {marque}
            </span>
          </>
        )}
        <span
          style={{
            position: 'absolute',
            bottom: 16,
            left: 18,
            fontFamily: "'IBM Plex Mono', monospace",
            fontSize: 11,
            letterSpacing: '.12em',
            color: 'var(--ink-3)',
          }}
        >
          LOT {lotNumber} · PLATE {String(selected + 1).padStart(2, '0')}
        </span>
      </div>

      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(4, 1fr)',
          gap: 14,
          marginBottom: 30,
        }}
      >
        {thumbs
          ? thumbs.slice(0, 4).map((img, i) => (
              <button
                key={img.storageKey}
                onClick={() => setSelected(i)}
                style={{
                  aspectRatio: '4/3',
                  border: `1px solid ${i === selected ? 'var(--accent)' : 'var(--line)'}`,
                  borderRadius: 3,
                  background: 'var(--surface-2)',
                  overflow: 'hidden',
                  cursor: 'pointer',
                  padding: 0,
                }}
              >
                <img
                  src={`/api/v1/images/${img.storageKey}`}
                  alt={`Plate ${i + 2}`}
                  loading="lazy"
                  style={{ width: '100%', height: '100%', objectFit: 'cover' }}
                />
              </button>
            ))
          : ['PLATE 02', 'PLATE 03', 'INTERIOR', 'ENGINE'].map((label) => (
              <div
                key={label}
                style={{
                  aspectRatio: '4/3',
                  border: '1px solid var(--line)',
                  borderRadius: 3,
                  background: 'var(--surface-2)',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                }}
              >
                <span
                  style={{
                    fontFamily: "'IBM Plex Mono', monospace",
                    fontSize: 10,
                    letterSpacing: '.12em',
                    color: 'var(--ink-3)',
                  }}
                >
                  {label}
                </span>
              </div>
            ))}
      </div>
    </>
  );
}
