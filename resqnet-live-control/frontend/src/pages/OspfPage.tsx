import React, { useEffect, useState } from 'react';
import { RefreshCw, Route as RouteIcon, GitCompare } from 'lucide-react';
import { api } from '../services/api';
import { Card } from '../components/Card';
import type { OSPFNeighbor } from '../types/network';

const OspfPage: React.FC = () => {
  const [neighbors, setNeighbors] = useState<OSPFNeighbor[]>([]);
  const [autoRefresh, setAutoRefresh] = useState(false);

  const loadNeighbors = () => {
    api
      .getOspfNeighbors()
      .then(setNeighbors)
      .catch(() => {});
  };

  useEffect(() => {
    loadNeighbors();
  }, []);

  useEffect(() => {
    if (!autoRefresh) return;
    const id = setInterval(loadNeighbors, 10000);
    return () => clearInterval(id);
  }, [autoRefresh]);

  return (
    <div className="space-y-6">
      <Card title="OSPF Area 0 Neighbor Adjacencies" icon={RouteIcon} accent="cyan">
        <div className="flex items-center justify-between mb-4">
          <p className="text-xs text-gray-400">
            Primary links use OSPF Cost 1; Backup links (H1–H2, H3–CTRL) use OSPF Cost 50.
          </p>
          <div className="flex items-center gap-3">
            <label className="flex items-center gap-2 text-xs text-gray-300 cursor-pointer">
              <input
                type="checkbox"
                checked={autoRefresh}
                onChange={(e) => setAutoRefresh(e.target.checked)}
                className="rounded"
              />
              Auto-refresh (10s)
            </label>
            <button
              onClick={loadNeighbors}
              className="flex items-center gap-1.5 px-3 py-1.5 rounded bg-noc-bg border border-noc-border hover:border-accent-cyan text-xs text-gray-200"
            >
              <RefreshCw size={12} /> Refresh
            </button>
          </div>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead className="text-xs uppercase text-gray-400 border-b border-noc-border">
              <tr>
                <th className="py-2.5">Router ID</th>
                <th className="py-2.5">Neighbor ID</th>
                <th className="py-2.5">State</th>
                <th className="py-2.5">Interface</th>
                <th className="py-2.5">Priority</th>
                <th className="py-2.5">Dead Time</th>
              </tr>
            </thead>
            <tbody className="font-mono text-xs divide-y divide-noc-border/60">
              {neighbors.map((n, idx) => (
                <tr key={idx} className="text-gray-200">
                  <td className="py-2.5">{n.router_id}</td>
                  <td className="py-2.5 text-accent-cyan">{n.neighbor_id}</td>
                  <td className="py-2.5 text-emerald-400">{n.state}</td>
                  <td className="py-2.5">{n.interface}</td>
                  <td className="py-2.5">{n.priority}</td>
                  <td className="py-2.5">{n.dead_time}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Card>

      {/* OSPF vs Static & Timer Comparison */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <Card title="OSPF Timer Tuning (E5 Reference)" icon={GitCompare} accent="green">
          <div className="space-y-2 text-xs text-gray-300">
            <div className="flex justify-between p-2 rounded bg-noc-bg border border-noc-border">
              <span>Default OSPF Timers (Hello 10s / Dead 40s)</span>
              <span className="font-mono text-amber-400">~41.2s convergence</span>
            </div>
            <div className="flex justify-between p-2 rounded bg-noc-bg border border-noc-border">
              <span>Tuned OSPF Timers (Hello 1s / Dead 4s)</span>
              <span className="font-mono text-emerald-400">~4.3s convergence</span>
            </div>
          </div>
        </Card>

        <Card title="OSPF vs Static Routing (E7 Reference)" icon={GitCompare} accent="orange">
          <div className="space-y-2 text-xs text-gray-300">
            <div className="flex justify-between p-2 rounded bg-noc-bg border border-noc-border">
              <span>Dynamic OSPF Area 0</span>
              <span className="font-mono text-emerald-400">Automatic backup reroute</span>
            </div>
            <div className="flex justify-between p-2 rounded bg-noc-bg border border-noc-border">
              <span>Static Routing (resqnet_v6_e7_static.pkt)</span>
              <span className="font-mono text-red-400">No automatic link failover</span>
            </div>
          </div>
        </Card>
      </div>
    </div>
  );
};

export default OspfPage;

