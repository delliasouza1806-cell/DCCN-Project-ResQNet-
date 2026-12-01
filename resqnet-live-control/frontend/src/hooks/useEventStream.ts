import { useState, useEffect, useRef, useCallback } from 'react';
import type { NetworkEvent } from '../types/network';
import { api } from '../services/api';

const MAX_EVENTS = 200;

export function useEventStream() {
  const [events, setEvents] = useState<NetworkEvent[]>([]);
  const [connected, setConnected] = useState(false);
  const eventSourceRef = useRef<EventSource | null>(null);
  const reconnectTimeoutRef = useRef<ReturnType<typeof setTimeout> | null>(null);

  const connect = useCallback(() => {
    if (eventSourceRef.current) {
      eventSourceRef.current.close();
    }

    try {
      const es = api.connectEventStream();
      eventSourceRef.current = es;

      es.onopen = () => {
        setConnected(true);
      };

      es.onmessage = (event) => {
        try {
          const parsed: NetworkEvent = JSON.parse(event.data);
          setEvents((prev) => {
            const updated = [parsed, ...prev];
            return updated.slice(0, MAX_EVENTS);
          });
        } catch {
          // Ignore malformed events
        }
      };

      es.onerror = () => {
        setConnected(false);
        es.close();
        eventSourceRef.current = null;

        // Reconnect after 5 seconds
        reconnectTimeoutRef.current = setTimeout(() => {
          connect();
        }, 5000);
      };
    } catch {
      setConnected(false);
      reconnectTimeoutRef.current = setTimeout(() => {
        connect();
      }, 5000);
    }
  }, []);

  useEffect(() => {
    // Load initial events
    api.getEvents(50).then((initialEvents) => {
      setEvents(initialEvents);
    }).catch(() => {
      // Events will come via SSE or stay empty
    });

    connect();

    return () => {
      if (eventSourceRef.current) {
        eventSourceRef.current.close();
      }
      if (reconnectTimeoutRef.current) {
        clearTimeout(reconnectTimeoutRef.current);
      }
    };
  }, [connect]);

  const clearEvents = useCallback(() => {
    setEvents([]);
  }, []);

  return { events, connected, clearEvents };
}
