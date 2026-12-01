import { useState, useEffect, useCallback, useRef } from 'react';
import type { ConnectionStatus, PTStatus } from '../types/network';
import { api } from '../services/api';

interface UseConnectionReturn {
  status: ConnectionStatus;
  mode: 'live' | 'offline';
  ptStatus: PTStatus | null;
  connect: (host?: string, port?: number, pktFile?: string) => Promise<void>;
  disconnect: () => Promise<void>;
  error: string | null;
}

export function useConnection(): UseConnectionReturn {
  const [status, setStatus] = useState<ConnectionStatus>('offline');
  const [mode, setMode] = useState<'live' | 'offline'>('offline');
  const [ptStatus, setPtStatus] = useState<PTStatus | null>(null);
  const [error, setError] = useState<string | null>(null);
  const intervalRef = useRef<ReturnType<typeof setInterval> | null>(null);

  const pollStatus = useCallback(async () => {
    try {
      const result = await api.getPTStatus();
      setPtStatus(result);
      if (result.connected) {
        setStatus('connected');
        setMode(result.mode);
      } else {
        setStatus('disconnected');
        setMode(result.mode || 'offline');
      }
      setError(null);
    } catch {
      setStatus('offline');
      setMode('offline');
      setPtStatus(null);
    }
  }, []);

  useEffect(() => {
    pollStatus();
    intervalRef.current = setInterval(pollStatus, 5000);
    return () => {
      if (intervalRef.current) clearInterval(intervalRef.current);
    };
  }, [pollStatus]);

  const connect = useCallback(
    async (host?: string, port?: number, pktFile?: string) => {
      setStatus('connecting');
      setError(null);
      try {
        const result = await api.connectPT(host, port, pktFile);
        setPtStatus(result);
        setStatus(result.connected ? 'connected' : 'disconnected');
        setMode(result.mode);
      } catch (err) {
        setStatus('disconnected');
        setError(err instanceof Error ? err.message : 'Connection failed');
      }
    },
    []
  );

  const disconnect = useCallback(async () => {
    try {
      await api.disconnectPT();
      setStatus('disconnected');
      setMode('offline');
      setPtStatus(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Disconnect failed');
    }
  }, []);

  return { status, mode, ptStatus, connect, disconnect, error };
}
