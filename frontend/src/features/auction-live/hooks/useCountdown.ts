import { useEffect, useRef, useState } from 'react';

interface CountdownResult {
  days: number;
  hours: number;
  minutes: number;
  seconds: number;
  isExpired: boolean;
  totalMs: number;
}

export function useCountdown(
  endTime: string | null | undefined,
  serverTime: string | null | undefined,
  onExpire?: () => void,
): CountdownResult {
  const offsetRef = useRef<number>(0);
  const firedRef = useRef(false);

  useEffect(() => {
    if (serverTime) {
      offsetRef.current = new Date(serverTime).getTime() - Date.now();
    }
    firedRef.current = false;
  }, [serverTime]);

  const [result, setResult] = useState<CountdownResult>(() => compute(endTime));

  useEffect(() => {
    if (!endTime) {
      setResult(zero());
      return;
    }

    function tick() {
      const now = Date.now() + offsetRef.current;
      const end = new Date(endTime!).getTime();
      const remaining = Math.max(0, end - now);
      const r = decompose(remaining);
      setResult(r);

      if (remaining === 0 && !firedRef.current) {
        firedRef.current = true;
        onExpire?.();
      }
    }

    tick();
    const id = setInterval(tick, 1000);
    return () => clearInterval(id);
  }, [endTime, onExpire]);

  return result;
}

function compute(endTime: string | null | undefined): CountdownResult {
  if (!endTime) return zero();
  const remaining = Math.max(0, new Date(endTime).getTime() - Date.now());
  return decompose(remaining);
}

function decompose(ms: number): CountdownResult {
  const totalSec = Math.floor(ms / 1000);
  const days = Math.floor(totalSec / 86400);
  const hours = Math.floor((totalSec % 86400) / 3600);
  const minutes = Math.floor((totalSec % 3600) / 60);
  const seconds = totalSec % 60;
  return { days, hours, minutes, seconds, isExpired: ms === 0, totalMs: ms };
}

function zero(): CountdownResult {
  return { days: 0, hours: 0, minutes: 0, seconds: 0, isExpired: false, totalMs: 0 };
}
