import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Activity,
  Building2,
  GitBranch,
  Network,
  Radio,
  Route as RouteIcon,
  Server,
  ShieldCheck,
} from 'lucide-react';
import { api } from '../services/api';
import { useConnection } from '../hooks/useConnection';
import { useEventStream } from '../hooks/useEventStream';
import { Card } from '../components/Card';
import { StatusBadge } from '../components/StatusBadge';
import { EventFeed } from '../components/EventFeed';
import { LoadingSpinner } from '../components/LoadingSpinner';
import type { NetworkTopology, OSPFNeighbor } from '../types/network';

const HOSPITALS = [
  {
    name: 'Hospital 1',
    router: 'R-H1',
    vlans: [
      'VLAN 110 Admin: 10.1.0.1/26',
      'VLAN 120 Doctors: 10.1.0.65/26',
      'VLAN 130 Nurses: 10.1.0.129/26',
      'VLAN 140 Emergency: 10.1.0.193/26',
    ],
    backup: 'H1–H2 Backup (172.16.0.20/30)',
  },
  {
    name: 'Hospital 2',
    router: 'R-H2',
    vlans: [
      'VLAN 110 Admin: 10.2.0.1/26',
      'VLAN 120 Doctors: 10.2.0.65/26',
      'VLAN 130 Nurses: 10.2.0.129/26',
      'VLAN 140 Emergency: 10.2.0.193/26',
    ],
    backup: 'H1–H2 Backup (172.16.0.20/30)',
  },
  {
    name: 'Hospital 3',
    router: 'R-H3',
    vlans: [
      'VLAN 110 Admin: 10.3.0.1/26',
      'VLAN 120 Doctors: 10.3.0.65/26',
      'VLAN 130 Nurses: 10.3.0.129/26',
      'VLAN 140 Emergency: 10.3.0.193/26',
    ],
    backup: 'H3–CTRL Backup (172.16.0.24/30)',
  },
];

const OverviewPage: React.FC = () => {
  const navigate = useNavigate();
  const { status: connStatus, mode } = useConnection();
  const { events } = useEventStream();
  const [topology, setTopology] = useState<NetworkTopology | null>(null);
  const [neighbors, setNeighbors] = useState<OSPFNeighbor[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    Promise.all([api.getTopology(), api.getOspfNeighbors()])
      .then(([topo, ospf]) => {
        if (!active) return;
        setTopology(topo);
        setNeighbors(ospf);
      })
      .catch(() => {})
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <LoadingSpinner size="lg" />
      </div>
    );
  }

  const deviceCount = topology?.devices.length ?? 0;
  const linkCount = topology?.links.length ?? 0;

  return (
    <div className="space-y-6">
      {/* Mode banner */}
      {mode === 'offline' && (
        <div className="flex items-center justify-between px-4 py-3 rounded-xl bg-amber-500/10 border border-amber-500/30 text-amber-300 text-sm">
          <span>
            <strong>Offline / Demo Mode:</strong> Displaying verified ResQNet reference topology. Connect Packet Tracer IPC in Settings for live execution.
          </span>
          <button
            onClick={() => navigate('/settings')}
            className="px-3 py-1 rounded-lg bg-amber-500/20 hover:bg-amber-500/30 text-amber-200 font-medium transition-colors"
          >
            Configure PT IPC
          </button>
        </div>
      )}

      {/* KPI Row */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <Card accent="cyan">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-xs uppercase tracking-wider text-gray-400">Total Devices</p>
              <p className="text-2xl font-bold text-gray-100 mt-1">{deviceCount}</p>
              <p className="text-xs text-gray-500 mt-1">6 Routers, 5 Switches, 2 Servers, PCs</p>
            </div>
            <Server size={28} className="text-accent-cyan opacity-80" />
          </div>
        </Card>

        <Card accent="green">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-xs uppercase tracking-wider text-gray-400">WAN Links</p>
              <p className="text-2xl font-bold text-gray-100 mt-1">{linkCount}</p>
              <p className="text-xs text-gray-500 mt-1">5 Primary (cost 1) + 2 Backup (cost 50)</p>
            </div>
            <GitBranch size={28} className="text-accent-green opacity-80" />
          </div>
        </Card>

        <Card accent="blue">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-xs uppercase tracking-wider text-gray-400">OSPF Neighbors</p>
              <p className="text-2xl font-bold text-gray-100 mt-1">{neighbors.length}</p>
              <p className="text-xs text-gray-500 mt-1">Area 0 Backbone Adjacencies</p>
            </div>
            <RouteIcon size={28} className="text-accent-blue opacity-80" />
          </div>
        </Card>

        <Card accent={mode === 'live' ? 'green' : 'orange'}>
          <div className="flex items-center justify-between">
            <div>
              <p className="text-xs uppercase tracking-wider text-gray-400">Control Mode</p>
              <div className="mt-2">
                <StatusBadge status={connStatus} size="md" pulse={connStatus === 'connected'} />
              </div>
              <p className="text-xs text-gray-500 mt-2">
                {mode === 'live' ? 'PTMP TCP 39000 Active' : 'Simulated / Reference Mode'}
              </p>
            </div>
            <Radio size={28} className={mode === 'live' ? 'text-accent-green' : 'text-accent-orange'} />
          </div>
        </Card>
      </div>

      {/* Middle Row: Quick Actions + Event Feed */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <Card title="Quick Actions" icon={Activity} accent="cyan">
          <div className="space-y-3">
            <button
              onClick={() => navigate('/topology')}
              className="w-full flex items-center gap-3 px-4 py-3 rounded-lg bg-noc-bg border border-noc-border hover:border-accent-cyan/50 text-left transition-colors"
            >
              <Network size={18} className="text-accent-cyan" />
              <div>
                <p className="text-sm font-medium text-gray-200">Inspect Live Topology</p>
                <p className="text-xs text-gray-500">Click routers, links, and hospital VLANs</p>
              </div>
            </button>
            <button
              onClick={() => navigate('/diagnostics')}
              className="w-full flex items-center gap-3 px-4 py-3 rounded-lg bg-noc-bg border border-noc-border hover:border-accent-green/50 text-left transition-colors"
            >
              <ShieldCheck size={18} className="text-accent-green" />
              <div>
                <p className="text-sm font-medium text-gray-200">Run Ping / DNS / HTTP Tests</p>
                <p className="text-xs text-gray-500">Verify www.resqnet.local &amp; reachability</p>
              </div>
            </button>
            <button
              onClick={() => navigate('/experiments')}
              className="w-full flex items-center gap-3 px-4 py-3 rounded-lg bg-noc-bg border border-noc-border hover:border-accent-orange/50 text-left transition-colors"
            >
              <RouteIcon size={18} className="text-accent-orange" />
              <div>
                <p className="text-sm font-medium text-gray-200">Launch Failover Experiments (E1–E7)</p>
                <p className="text-xs text-gray-500">Test OSPF rerouting &amp; convergence</p>
              </div>
            </button>
          </div>
        </Card>

        <Card title="Recent Network Events" icon={Radio} accent="blue" className="lg:col-span-2">
          <EventFeed events={events} maxItems={8} compact />
        </Card>
      </div>

      {/* Hospital Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {HOSPITALS.map((h) => (
          <Card key={h.name} title={h.name} icon={Building2} accent="cyan">
            <div className="space-y-2 text-xs">
              <div className="flex items-center justify-between text-gray-400">
                <span>Edge Router</span>
                <span className="font-mono text-accent-cyan font-semibold">{h.router}</span>
              </div>
              <div className="border-t border-noc-border pt-2 space-y-1">
                {h.vlans.map((v) => (
                  <p key={v} className="font-mono text-gray-300">
                    {v}
                  </p>
                ))}
              </div>
              <p className="text-amber-400/90 pt-1">{h.backup}</p>
            </div>
          </Card>
        ))}
      </div>
    </div>
  );
};

export default OverviewPage;

