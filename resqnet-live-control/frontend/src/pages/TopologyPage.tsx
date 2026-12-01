import React, { useEffect, useState } from 'react';
import { Network, RefreshCw, Server, Shield, Cpu } from 'lucide-react';
import { api } from '../services/api';
import { Card } from '../components/Card';
import { StatusBadge } from '../components/StatusBadge';
import { LoadingSpinner } from '../components/LoadingSpinner';
import type { NetworkDevice, NetworkLink, NetworkTopology } from '../types/network';

interface NodePos {
  x: number;
  y: number;
  label: string;
  sublabel: string;
}

const NODE_POSITIONS: Record<string, NodePos> = {
  'R-CORE': { x: 400, y: 230, label: 'R-CORE', sublabel: '3560 Backbone (1.1.1.1)' },
  'R-CTRL': { x: 160, y: 90, label: 'R-CTRL', sublabel: 'Control Centre (2.2.2.2)' },
  'R-H1': { x: 640, y: 90, label: 'R-H1', sublabel: 'Hospital 1 (3.3.3.3)' },
  'R-H2': { x: 680, y: 240, label: 'R-H2', sublabel: 'Hospital 2 (4.4.4.4)' },
  'R-H3': { x: 600, y: 390, label: 'R-H3', sublabel: 'Hospital 3 (5.5.5.5)' },
  'R-AMB': { x: 180, y: 380, label: 'R-AMB', sublabel: 'Ambulance (6.6.6.6)' },
  'SRV-PORTAL': { x: 65, y: 175, label: 'SRV-PORTAL', sublabel: '10.10.0.66' },
  'SRV-DHCP': { x: 155, y: 205, label: 'SRV-DHCP', sublabel: '10.10.0.67' },
};

const WAN_LINKS_FALLBACK: Array<{
  id: string;
  src: string;
  dst: string;
  type: 'primary' | 'backup';
  cost: number;
  subnet: string;
}> = [
  { id: 'L1', src: 'R-CORE', dst: 'R-CTRL', type: 'primary', cost: 1, subnet: '172.16.0.0/30' },
  { id: 'L2', src: 'R-CORE', dst: 'R-H1', type: 'primary', cost: 1, subnet: '172.16.0.4/30' },
  { id: 'L3', src: 'R-CORE', dst: 'R-H2', type: 'primary', cost: 1, subnet: '172.16.0.8/30' },
  { id: 'L4', src: 'R-CORE', dst: 'R-H3', type: 'primary', cost: 1, subnet: '172.16.0.12/30' },
  { id: 'L5', src: 'R-CORE', dst: 'R-AMB', type: 'primary', cost: 1, subnet: '172.16.0.16/30' },
  { id: 'B1', src: 'R-H1', dst: 'R-H2', type: 'backup', cost: 50, subnet: '172.16.0.20/30' },
  { id: 'B2', src: 'R-H3', dst: 'R-CTRL', type: 'backup', cost: 50, subnet: '172.16.0.24/30' },
  { id: 'S1', src: 'R-CTRL', dst: 'SRV-PORTAL', type: 'primary', cost: 1, subnet: '10.10.0.64/26' },
  { id: 'S2', src: 'R-CTRL', dst: 'SRV-DHCP', type: 'primary', cost: 1, subnet: '10.10.0.64/26' },
];

const TopologyPage: React.FC = () => {
  const [topology, setTopology] = useState<NetworkTopology | null>(null);
  const [selectedDevice, setSelectedDevice] = useState<NetworkDevice | null>(null);
  const [selectedLink, setSelectedLink] = useState<NetworkLink | null>(null);
  const [loading, setLoading] = useState(true);

  const loadTopology = () => {
    setLoading(true);
    api
      .getTopology()
      .then((topo) => {
        setTopology(topo);
        if (!selectedDevice && topo.devices.length > 0) {
          setSelectedDevice(topo.devices[0]);
        }
      })
      .catch(() => {})
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadTopology();
  }, []);

  const handleSelectNode = (name: string) => {
    setSelectedLink(null);
    const dev = topology?.devices.find((d) => d.name === name) ?? null;
    setSelectedDevice(dev);
  };

  if (loading && !topology) {
    return (
      <div className="flex items-center justify-center h-64">
        <LoadingSpinner size="lg" />
      </div>
    );
  }

  return (
    <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
      {/* Interactive SVG Map */}
      <Card
        title="ResQNet Interactive Topology"
        icon={Network}
        accent="cyan"
        className="xl:col-span-2"
      >
        <div className="flex items-center justify-between mb-3 text-xs text-gray-400">
          <div className="flex items-center gap-4">
            <span className="flex items-center gap-1.5">
              <span className="w-4 h-0.5 bg-cyan-400 inline-block" /> Primary OSPF Link (Cost 1)
            </span>
            <span className="flex items-center gap-1.5">
              <span className="w-4 h-0.5 border-t-2 border-dashed border-amber-400 inline-block" /> Backup OSPF Link (Cost 50)
            </span>
          </div>
          <button
            onClick={loadTopology}
            className="flex items-center gap-1.5 px-2.5 py-1 rounded bg-noc-bg border border-noc-border hover:border-accent-cyan text-gray-300"
          >
            <RefreshCw size={12} /> Refresh
          </button>
        </div>

        <div className="bg-noc-bg rounded-xl border border-noc-border overflow-hidden">
          <svg viewBox="0 0 800 470" className="w-full h-auto select-none">
            {/* WAN + Server Links */}
            {WAN_LINKS_FALLBACK.map((lnk) => {
              const p1 = NODE_POSITIONS[lnk.src];
              const p2 = NODE_POSITIONS[lnk.dst];
              if (!p1 || !p2) return null;
              const isBackup = lnk.type === 'backup';
              const midX = (p1.x + p2.x) / 2;
              const midY = (p1.y + p2.y) / 2;
              return (
                <g key={lnk.id}>
                  <line
                    x1={p1.x}
                    y1={p1.y}
                    x2={p2.x}
                    y2={p2.y}
                    stroke={isBackup ? '#f59e0b' : '#06b6d4'}
                    strokeWidth={isBackup ? 2 : 2.5}
                    strokeDasharray={isBackup ? '6,5' : undefined}
                    opacity={0.75}
                  />
                  <rect
                    x={midX - 38}
                    y={midY - 9}
                    width={76}
                    height={16}
                    rx={4}
                    fill="#0a0e1a"
                    stroke="#1e293b"
                  />
                  <text
                    x={midX}
                    y={midY + 3}
                    textAnchor="middle"
                    fontSize={9}
                    fill={isBackup ? '#fbbf24' : '#67e8f9'}
                    fontFamily="monospace"
                  >
                    {lnk.subnet}
                  </text>
                </g>
              );
            })}

            {/* Nodes */}
            {Object.entries(NODE_POSITIONS).map(([name, pos]) => {
              const isSelected = selectedDevice?.name === name;
              const isCore = name === 'R-CORE';
              const isServer = name.startsWith('SRV-');
              const radius = isCore ? 28 : isServer ? 18 : 24;
              const fill = isCore
                ? '#0e7490'
                : isServer
                ? '#1e3a8a'
                : '#111827';
              const stroke = isSelected
                ? '#10b981'
                : isCore
                ? '#22d3ee'
                : isServer
                ? '#60a5fa'
                : '#38bdf8';

              return (
                <g
                  key={name}
                  onClick={() => handleSelectNode(name)}
                  className="cursor-pointer"
                >
                  <circle
                    cx={pos.x}
                    cy={pos.y}
                    r={radius}
                    fill={fill}
                    stroke={stroke}
                    strokeWidth={isSelected ? 3 : 2}
                  />
                  <text
                    x={pos.x}
                    y={pos.y + 4}
                    textAnchor="middle"
                    fontSize={isServer ? 8 : 10}
                    fontWeight="bold"
                    fill="#f8fafc"
                  >
                    {name.replace('SRV-', '')}
                  </text>
                  <text
                    x={pos.x}
                    y={pos.y + radius + 14}
                    textAnchor="middle"
                    fontSize={10}
                    fill="#cbd5e1"
                    fontWeight="600"
                  >
                    {pos.label}
                  </text>
                  <text
                    x={pos.x}
                    y={pos.y + radius + 26}
                    textAnchor="middle"
                    fontSize={8.5}
                    fill="#64748b"
                  >
                    {pos.sublabel}
                  </text>
                </g>
              );
            })}
          </svg>
        </div>

        {/* Device Quick Selector Strip */}
        <div className="mt-4 flex flex-wrap gap-2">
          {topology?.devices.map((dev) => (
            <button
              key={dev.name}
              onClick={() => handleSelectNode(dev.name)}
              className={`px-2.5 py-1 rounded text-xs font-mono border transition-colors ${
                selectedDevice?.name === dev.name
                  ? 'bg-accent-cyan/20 border-accent-cyan text-accent-cyan'
                  : 'bg-noc-bg border-noc-border text-gray-400 hover:text-gray-200'
              }`}
            >
              {dev.name}
            </button>
          ))}
        </div>
      </Card>

      {/* Right-side Device / Link Detail Drawer */}
      <Card
        title={selectedDevice ? `Device: ${selectedDevice.name}` : 'Select a Device'}
        icon={selectedDevice?.device_type === 'server' ? Server : Cpu}
        accent="green"
      >
        {selectedDevice ? (
          <div className="space-y-4 text-sm">
            <div className="flex items-center justify-between">
              <span className="text-gray-400">Status</span>
              <StatusBadge status={selectedDevice.status} />
            </div>
            <div className="flex items-center justify-between">
              <span className="text-gray-400">Model</span>
              <span className="font-mono text-gray-200">{selectedDevice.model}</span>
            </div>
            {selectedDevice.router_id && (
              <div className="flex items-center justify-between">
                <span className="text-gray-400">OSPF Router ID</span>
                <span className="font-mono text-accent-cyan">{selectedDevice.router_id}</span>
              </div>
            )}

            {/* Interfaces */}
            <div className="border-t border-noc-border pt-3">
              <h4 className="text-xs font-semibold uppercase tracking-wider text-gray-400 mb-2">
                Interfaces ({selectedDevice.interfaces.length})
              </h4>
              <div className="space-y-1.5 max-h-56 overflow-y-auto pr-1">
                {selectedDevice.interfaces.map((iface) => (
                  <div
                    key={iface.name}
                    className="p-2 rounded bg-noc-bg border border-noc-border text-xs"
                  >
                    <div className="flex items-center justify-between">
                      <span className="font-mono text-gray-200 font-semibold">{iface.name}</span>
                      <span className="font-mono text-accent-cyan">
                        {iface.ip_address || 'unassigned'}
                      </span>
                    </div>
                    {iface.description && (
                      <p className="text-gray-500 mt-0.5">{iface.description}</p>
                    )}
                  </div>
                ))}
              </div>
            </div>

            {/* Associated VLANs */}
            {selectedDevice.vlans.length > 0 && (
              <div className="border-t border-noc-border pt-3">
                <h4 className="text-xs font-semibold uppercase tracking-wider text-gray-400 mb-2 flex items-center gap-1.5">
                  <Shield size={13} /> VLAN Segments ({selectedDevice.vlans.length})
                </h4>
                <div className="space-y-1.5">
                  {selectedDevice.vlans.map((v) => (
                    <div
                      key={v.id}
                      className="p-2 rounded bg-noc-bg border border-noc-border text-xs flex items-center justify-between"
                    >
                      <span className="text-gray-300">
                        VLAN {v.id} ({v.name})
                      </span>
                      <span className="font-mono text-emerald-400">{v.gateway}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        ) : selectedLink ? (
          <div className="text-sm text-gray-400">Link {selectedLink.id}</div>
        ) : (
          <p className="text-sm text-gray-500">Click any node in the topology map to inspect its interfaces and VLANs.</p>
        )}
      </Card>
    </div>
  );
};

export default TopologyPage;

