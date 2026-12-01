import React, { useEffect, useState } from 'react';
import { Settings as SettingsIcon, Wifi, WifiOff } from 'lucide-react';
import { api } from '../services/api';
import { useConnection } from '../hooks/useConnection';
import { Card } from '../components/Card';
import { StatusBadge } from '../components/StatusBadge';

const SettingsPage: React.FC = () => {
  const { status, mode, connect, disconnect } = useConnection();
  const [host, setHost] = useState('127.0.0.1');
  const [port, setPort] = useState(39000);
  const [pktFile, setPktFile] = useState(
    '/home/chirag/Desktop/GEC/DCCN/Project/DCCN-Project-ResQNet-/pkt/resqnet_v6.pkt'
  );
  const [message, setMessage] = useState<string | null>(null);

  useEffect(() => {
    api
      .getPTStatus()
      .then((s) => {
        setHost(s.host);
        setPort(s.port);
        setPktFile(s.pkt_file);
      })
      .catch(() => {});
  }, []);

  const handleConnect = async () => {
    setMessage(null);
    try {
      await api.connectPT(host, port, pktFile);
      await connect();
      setMessage('Connected to Packet Tracer IPC.');
    } catch (err) {
      setMessage(err instanceof Error ? err.message : 'Failed to connect to PT IPC.');
    }
  };

  const handleDisconnect = async () => {
    await disconnect();
    setMessage('Disconnected. Offline / Demo mode active.');
  };

  return (
    <div className="max-w-3xl space-y-6">
      <Card title="Packet Tracer IPC Connection" icon={SettingsIcon} accent="cyan">
        <div className="space-y-4 text-sm">
          <div className="flex items-center justify-between p-3 rounded-lg bg-noc-bg border border-noc-border">
            <div>
              <p className="text-gray-300 font-medium">Current Mode</p>
              <p className="text-xs text-gray-500">
                {mode === 'live'
                  ? 'Live commands execute against Packet Tracer.'
                  : 'Offline/Demo mode uses verified reference topology.'}
              </p>
            </div>
            <StatusBadge status={status} size="md" pulse={status === 'connected'} />
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs text-gray-400 mb-1">PTMP Host</label>
              <input
                type="text"
                value={host}
                onChange={(e) => setHost(e.target.value)}
                className="w-full px-3 py-2 rounded bg-noc-bg border border-noc-border text-gray-200 font-mono"
              />
            </div>
            <div>
              <label className="block text-xs text-gray-400 mb-1">PTMP Port</label>
              <input
                type="number"
                value={port}
                onChange={(e) => setPort(Number(e.target.value))}
                className="w-full px-3 py-2 rounded bg-noc-bg border border-noc-border text-gray-200 font-mono"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs text-gray-400 mb-1">Authoritative .pkt File</label>
            <input
              type="text"
              value={pktFile}
              onChange={(e) => setPktFile(e.target.value)}
              className="w-full px-3 py-2 rounded bg-noc-bg border border-noc-border text-gray-200 font-mono text-xs"
            />
          </div>

          <div className="flex gap-3 pt-2">
            <button
              onClick={handleConnect}
              className="flex items-center gap-2 px-4 py-2 rounded-lg bg-accent-green text-gray-950 font-semibold text-sm hover:bg-emerald-400"
            >
              <Wifi size={15} /> Connect to Packet Tracer
            </button>
            <button
              onClick={handleDisconnect}
              className="flex items-center gap-2 px-4 py-2 rounded-lg bg-noc-bg border border-noc-border text-gray-300 text-sm hover:border-red-500/40"
            >
              <WifiOff size={15} /> Switch to Offline Mode
            </button>
          </div>

          {message && (
            <p className="p-3 rounded bg-noc-bg border border-noc-border text-xs text-cyan-300">
              {message}
            </p>
          )}
        </div>
      </Card>
    </div>
  );
};

export default SettingsPage;

