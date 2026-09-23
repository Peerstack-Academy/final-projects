import { useCallback, useEffect, useRef, useState } from 'react';
import { Client, type IMessage } from '@stomp/stompjs';
import SockJS from 'sockjs-client';
import type { AuctionEvent, ConnectionState } from '../types/auctionLive.types';

interface UseAuctionSocketOptions {
  onEvent: (ev: AuctionEvent) => void;
}

const MAX_DELAY_MS = 30_000;
const BASE_DELAY_MS = 1_000;
const MAX_ATTEMPTS = 10;

function jitter(ms: number): number {
  return ms + Math.random() * ms * 0.3;
}

export function useAuctionSocket(
  auctionId: string,
  { onEvent }: UseAuctionSocketOptions,
) {
  const [connectionState, setConnectionState] = useState<ConnectionState>('connecting');
  const clientRef = useRef<Client | null>(null);
  const attemptRef = useRef(0);
  const onEventRef = useRef(onEvent);
  onEventRef.current = onEvent;

  const connect = useCallback(() => {
    const tok = localStorage.getItem('auctionhub_token');

    const client = new Client({
      webSocketFactory: () => new SockJS('/ws'),
      connectHeaders: tok ? { Authorization: `Bearer ${tok}` } : {},
      reconnectDelay: 0,

      onConnect: () => {
        attemptRef.current = 0;
        setConnectionState('connected');

        client.subscribe(`/topic/auctions/${auctionId}`, (msg: IMessage) => {
          try {
            const ev = JSON.parse(msg.body) as AuctionEvent;
            onEventRef.current(ev);
          } catch {
            // malformed frame — ignore
          }
        });
      },

      onDisconnect: () => {
        setConnectionState('disconnected');
      },

      onStompError: () => {
        setConnectionState('reconnecting');
        scheduleReconnect();
      },

      onWebSocketError: () => {
        setConnectionState('reconnecting');
        scheduleReconnect();
      },
    });

    clientRef.current = client;
    client.activate();
  }, [auctionId]);

  function scheduleReconnect() {
    if (attemptRef.current >= MAX_ATTEMPTS) {
      setConnectionState('disconnected');
      return;
    }
    const delay = Math.min(BASE_DELAY_MS * Math.pow(2, attemptRef.current), MAX_DELAY_MS);
    attemptRef.current += 1;
    setTimeout(() => {
      if (clientRef.current) {
        clientRef.current.deactivate().then(() => connect());
      } else {
        connect();
      }
    }, jitter(delay));
  }

  const reconnect = useCallback(() => {
    attemptRef.current = 0;
    setConnectionState('connecting');
    if (clientRef.current) {
      clientRef.current.deactivate().then(() => connect());
    } else {
      connect();
    }
  }, [connect]);

  useEffect(() => {
    connect();
    return () => {
      clientRef.current?.deactivate();
    };
  }, [connect]);

  useEffect(() => {
    const handleVisibilityChange = () => {
      if (document.visibilityState === 'visible') {
        if (connectionState !== 'connected') {
          reconnect();
        }
      }
    };
    document.addEventListener('visibilitychange', handleVisibilityChange);
    return () => document.removeEventListener('visibilitychange', handleVisibilityChange);
  }, [connectionState, reconnect]);

  return { connectionState, reconnect };
}
