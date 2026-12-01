import React, { useState } from 'react';
import { Activity, Globe, Send, Server } from 'lucide-react';
import { api } from '../services/api';
import { Card } from '../components/Card';
import { StatusBadge } from '../components/StatusBadge';
import type {
  DiagnosticResult,
  NetworkInterface,
  PingResult,
  RoutingEntry,
} from '../types/network';

const DEVICES = ['R-CORE', 'R-CTRL', 'R-H1', 'R-H2', 'R-H3', 'R-AMB'];

const DiagnosticsPage: React.FC = () => {
  // Ping state
  const [pingSrc, setPingSrc] = useState('R-H1');
  const [pingDst, setPingDst] = useState('10.10.0.66');
  const [pingCount, setPingCount] = useState(4);
  const [pingRes, setPingRes] = useState<PingResult | null>(null);
  const [pingLoading, setPingLoading] = useState(false);

  // DNS / HTTP state
  const [hostname, setHostname] = useState('www.resqnet.local');
  const [dnsRes, setDnsRes] = useState<DiagnosticResult | null>(null);
  const [url, setUrl] = useState('http://www.resqnet.local');
  const [httpRes, setHttpRes] = useState<DiagnosticResult | null>(null);

  // Routing & Interface viewer
  const [inspectDevice, setInspectDevice] = useState('R-CORE');
  const [routes, setRoutes] = useState<RoutingEntry[]>([]);
  const [interfaces, setInterfaces] = useState<NetworkInterface[]>([]);

  const handlePing = async () => {
    setPingLoading(true);
    try {
      const res = await api.postPing(pingSrc, pingDst, pingCount);
      setPingRes(res);
    } finally {
      setPingLoading(false);
    }
  };

  const handleDns = async () => {
    const res = await api.postDns(hostname);
    setDnsRes(res);
  };

  const handleHttp = async () => {
    const res = await api.postHttp(url);
    setHttpRes(res);
  };

  const loadDeviceTables = async (dev: string) => {
    setInspectDevice(dev);
    const [rt, ifaces] = await Promise.all([
      api.getRoutingTable(dev),
      api.getInterfaces(dev),
    ]);
    setRoutes(rt);
    setInterfaces(ifaces);
  };

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Ping Test */}
        <Card title="ICMP Ping Test" icon={Send} accent="cyan">
          <div className="space-y-3">
            <div className="grid grid-cols-3 gap-2">
              <select
                value={pingSrc}
                onChange={(e) => setPingSrc(e.target.value)}
                className="px-3 py-2 rounded bg-noc-bg border border-noc-border text-sm text-gray-200 font-mono"
              >
                {DEVICES.map((d) => (
                  <option key={d} value={d}>
                    {d}
                  </option>
                ))}
              </select>
              <input
                type="text"
                value={pingDst}
                onChange={(e) => setPingDst(e.target.value)}
                placeholder="Destination IP"
                className="px-3 py-2 rounded bg-noc-bg border border-noc-border text-sm text-gray-200 font-mono"
              />
              <input
                type="number"
                min={1}
                max={20}
                value={pingCount}
                onChange={(e) => setPingCount(Number(e.target.value))}
                className="px-3 py-2 rounded bg-noc-bg border border-noc-border text-sm text-gray-200 font-mono"
              />
            </div>

            <button
              onClick={handlePing}
              disabled={pingLoading}
              className="px-4 py-2 rounded-lg bg-accent-cyan text-gray-950 font-semibold text-sm hover:bg-cyan-400"
            >
              {pingLoading ? 'Pinging...' : 'Run Ping Test'}
            </button>

            {pingRes && (
              <div className="p-3 rounded-lg bg-noc-bg border border-noc-border text-xs space-y-2">
                <div className="flex items-center justify-between">
                  <span className="text-gray-400">
                    {pingRes.source} → {pingRes.destination}
                  </span>
                  <StatusBadge status={pingRes.success ? 'up' : 'down'} />
                </div>
                <div className="grid grid-cols-4 gap-2 font-mono text-gray-200">
                  <div>Sent: {pingRes.packets_sent}</div>
                  <div>Recv: {pingRes.packets_received}</div>
                  <div>Loss: {pingRes.loss_percent}%</div>
                  <div>Avg: {pingRes.rtt_avg}ms</div>
                </div>
                <pre className="text-emerald-400 whitespace-pre-wrap">{pingRes.output}</pre>
              </div>
            )}
          </div>
        </Card>

        {/* DNS & HTTP */}
        <Card title="DNS & HTTP Portal Verification" icon={Globe} accent="green">
          <div className="space-y-4">
            <div className="flex gap-2">
              <input
                type="text"
                value={hostname}
                onChange={(e) => setHostname(e.target.value)}
                className="flex-1 px-3 py-2 rounded bg-noc-bg border border-noc-border text-sm text-gray-200 font-mono"
              />
              <button
                onClick={handleDns}
                className="px-4 py-2 rounded-lg bg-accent-green text-gray-950 font-semibold text-sm hover:bg-emerald-400"
              >
                Test DNS
              </button>
            </div>
            {dnsRes && (
              <div className="p-2.5 rounded bg-noc-bg border border-noc-border text-xs font-mono text-emerald-400">
                {dnsRes.output}
              </div>
            )}

            <div className="flex gap-2">
              <input
                type="text"
                value={url}
                onChange={(e) => setUrl(e.target.value)}
                className="flex-1 px-3 py-2 rounded bg-noc-bg border border-noc-border text-sm text-gray-200 font-mono"
              />
              <button
                onClick={handleHttp}
                className="px-4 py-2 rounded-lg bg-accent-blue text-white font-semibold text-sm hover:bg-blue-400"
              >
                Test HTTP
              </button>
            </div>
            {httpRes && (
              <div className="p-2.5 rounded bg-noc-bg border border-noc-border text-xs font-mono text-cyan-300">
                {httpRes.output}
              </div>
            )}
          </div>
        </Card>
      </div>

      {/* Routing & Interfaces Inspector */}
      <Card title="Routing Table & Interface Inspector" icon={Server} accent="blue">
        <div className="flex items-center gap-3 mb-4">
          <select
            value={inspectDevice}
            onChange={(e) => loadDeviceTables(e.target.value)}
            className="px-3 py-2 rounded bg-noc-bg border border-noc-border text-sm text-gray-200 font-mono"
          >
            {DEVICES.map((d) => (
              <option key={d} value={d}>
                {d}
              </option>
            ))}
          </select>
          <button
            onClick={() => loadDeviceTables(inspectDevice)}
            className="flex items-center gap-1.5 px-4 py-2 rounded-lg bg-noc-bg border border-noc-border hover:border-accent-cyan text-sm text-gray-200"
          >
            <Activity size={14} /> Load Tables
          </button>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
          <div className="overflow-x-auto">
            <h4 className="text-xs uppercase tracking-wider text-gray-400 mb-2">
              Routing Table ({routes.length})
            </h4>
            <table className="w-full text-xs text-left">
              <thead className="text-gray-400 border-b border-noc-border">
                <tr>
                  <th className="py-2">Proto</th>
                  <th className="py-2">Network</th>
                  <th className="py-2">Next Hop</th>
                  <th className="py-2">Metric</th>
                </tr>
              </thead>
              <tbody className="font-mono divide-y divide-noc-border/50">
                {routes.map((r, i) => (
                  <tr key={i} className="text-gray-300">
                    <td className="py-1.5 text-accent-cyan">{r.protocol}</td>
                    <td className="py-1.5">{r.network}</td>
                    <td className="py-1.5">{r.next_hop}</td>
                    <td className="py-1.5">{r.metric}</td>
                  </tr>
                ))}
                {routes.length === 0 && (
                  <tr>
                    <td colSpan={4} className="py-4 text-gray-500">
                      Click Load Tables to inspect {inspectDevice}.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>

          <div className="overflow-x-auto">
            <h4 className="text-xs uppercase tracking-wider text-gray-400 mb-2">
              Interfaces ({interfaces.length})
            </h4>
            <table className="w-full text-xs text-left">
              <thead className="text-gray-400 border-b border-noc-border">
                <tr>
                  <th className="py-2">Interface</th>
                  <th className="py-2">IP Address</th>
                  <th className="py-2">Status</th>
                </tr>
              </thead>
              <tbody className="font-mono divide-y divide-noc-border/50">
                {interfaces.map((iface) => (
                  <tr key={iface.name} className="text-gray-300">
                    <td className="py-1.5">{iface.name}</td>
                    <td className="py-1.5 text-accent-cyan">{iface.ip_address || 'unassigned'}</td>
                    <td className="py-1.5">
                      <StatusBadge status={iface.status} />
                    </td>
                  </tr>
                ))}
                {interfaces.length === 0 && (
                  <tr>
                    <td colSpan={3} className="py-4 text-gray-500">
                      Click Load Tables to inspect interfaces.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </div>
      </Card>
    </div>
  );
};

export default DiagnosticsPage;

