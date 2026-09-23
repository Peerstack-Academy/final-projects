import { useEffect, useState } from 'react';

function decodeUserId(): number | null {
  const token = localStorage.getItem('auctionhub_token');
  if (!token) return null;
  try {
    const parts = token.split('.');
    if (parts.length !== 3) return null;
    const padded = parts[1].replace(/-/g, '+').replace(/_/g, '/');
    const json = atob(padded.padEnd(padded.length + ((4 - (padded.length % 4)) % 4), '='));
    const payload = JSON.parse(json) as Record<string, unknown>;
    const sub = payload['sub'];
    const id = typeof sub === 'string' ? parseInt(sub, 10) : typeof sub === 'number' ? sub : NaN;
    return isNaN(id) ? null : id;
  } catch {
    return null;
  }
}

export function useCurrentUser(): { userId: number | null } {
  const [userId, setUserId] = useState<number | null>(decodeUserId);

  useEffect(() => {
    function sync() {
      setUserId(decodeUserId());
    }
    window.addEventListener('storage', sync);
    return () => window.removeEventListener('storage', sync);
  }, []);

  return { userId };
}
