import React from 'react';
import { Routes, Route, NavLink, useLocation } from 'react-router-dom';
import {
  LayoutDashboard,
  Network,
  Terminal,
  Activity,
  Route as RouteIcon,
  FlaskConical,
  ScrollText,
  FileBarChart,
  Settings,
  Radio,
  Wifi,
  WifiOff,
} from 'lucide-react';
import { useConnection } from '../hooks/useConnection';
import { useEventStream } from '../hooks/useEventStream';
import OverviewPage from '../pages/OverviewPage';
import TopologyPage from '../pages/TopologyPage';
import ConsolePage from '../pages/ConsolePage';
import DiagnosticsPage from '../pages/DiagnosticsPage';
import OspfPage from '../pages/OspfPage';
import ExperimentsPage from '../pages/ExperimentsPage';
import EventLogPage from '../pages/EventLogPage';
import ReportsPage from '../pages/ReportsPage';
import SettingsPage from '../pages/SettingsPage';
import type { ConnectionStatus as CS } from '../types/network';

const navItems = [
  { path: '/', label: 'Overview', icon: LayoutDashboard },
  { path: '/topology', label: 'Live Topology', icon: Network },
  { path: '/console', label: 'CLI Console', icon: Terminal },
  { path: '/diagnostics', label: 'Diagnostics', icon: Activity },
  { path: '/ospf', label: 'OSPF & Routing', icon: RouteIcon },
  { path: '/experiments', label: 'Experiments', icon: FlaskConical },
  { path: '/events', label: 'Event Log', icon: ScrollText },
  { path: '/reports', label: 'Reports', icon: FileBarChart },
  { path: '/settings', label: 'Settings', icon: Settings },
];

const connectionColors: Record<CS, string> = {
  connected: 'bg-emerald-500',
  connecting: 'bg-yellow-500',
  disconnected: 'bg-red-500',
  offline: 'bg-gray-500',
};

const connectionLabels: Record<CS, string> = {
  connected: 'Connected',
  connecting: 'Connecting…',
  disconnected: 'Disconnected',
  offline: 'Offline',
};

const App: React.FC = () => {
  const location = useLocation();
  const { status: connStatus, mode } = useConnection();
  const { events } = useEventStream();

  return (
    <div className="flex h-screen overflow-hidden">
      {/* ─── Sidebar ─────────────────────────────────────────────── */}
      <aside className="w-60 shrink-0 bg-noc-card border-r border-noc-border flex flex-col">
        {/* Logo */}
        <div className="flex items-center gap-3 px-5 py-5 border-b border-noc-border">
          <div className="relative">
            <Radio size={28} className="text-accent-cyan" />
            <span className="absolute -top-0.5 -right-0.5 h-2.5 w-2.5 rounded-full bg-accent-green animate-pulse" />
          </div>
          <div>
            <h1 className="text-base font-bold text-gray-100 leading-tight">ResQNet</h1>
            <p className="text-[10px] uppercase tracking-[0.2em] text-gray-500">Control Centre</p>
          </div>
        </div>

        {/* Navigation */}
        <nav className="flex-1 overflow-y-auto py-3 px-3 space-y-0.5">
          {navItems.map(({ path, label, icon: Icon }) => {
            const isActive =
              path === '/' ? location.pathname === '/' : location.pathname.startsWith(path);
            return (
              <NavLink
                key={path}
                to={path}
                className={`flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-all duration-150 ${
                  isActive
                    ? 'bg-accent-cyan/10 text-accent-cyan border border-accent-cyan/20'
                    : 'text-gray-400 hover:text-gray-200 hover:bg-white/5 border border-transparent'
                }`}
              >
                <Icon size={18} />
                <span>{label}</span>
              </NavLink>
            );
          })}
        </nav>

        {/* Sidebar footer */}
        <div className="px-4 py-3 border-t border-noc-border">
          <div className="flex items-center gap-2">
            {connStatus === 'connected' ? (
              <Wifi size={14} className="text-emerald-400" />
            ) : (
              <WifiOff size={14} className="text-gray-500" />
            )}
            <span className="text-xs text-gray-500">v1.0.0</span>
          </div>
        </div>
      </aside>

      {/* ─── Main Area ───────────────────────────────────────────── */}
      <div className="flex-1 flex flex-col overflow-hidden">
        {/* Header */}
        <header className="h-14 shrink-0 bg-noc-card border-b border-noc-border flex items-center justify-between px-6">
          <h2 className="text-lg font-semibold text-gray-100">
            ResQNet Live Control Centre
          </h2>
          <div className="flex items-center gap-4">
            {/* Mode Badge */}
            <span
              className={`px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider ${
                mode === 'live'
                  ? 'bg-accent-green/20 text-accent-green border border-accent-green/30'
                  : 'bg-gray-500/20 text-gray-400 border border-gray-500/30'
              }`}
            >
              {mode}
            </span>

            {/* Connection Status Pill */}
            <div className="flex items-center gap-2 px-3 py-1.5 rounded-full bg-noc-bg border border-noc-border">
              <span
                className={`h-2 w-2 rounded-full ${connectionColors[connStatus]} ${
                  connStatus === 'connecting' ? 'animate-pulse' : ''
                }`}
              />
              <span className="text-xs text-gray-400">{connectionLabels[connStatus]}</span>
            </div>
          </div>
        </header>

        {/* Content */}
        <main className="flex-1 overflow-y-auto p-6">
          <Routes>
            <Route path="/" element={<OverviewPage />} />
            <Route path="/topology" element={<TopologyPage />} />
            <Route path="/console" element={<ConsolePage />} />
            <Route path="/diagnostics" element={<DiagnosticsPage />} />
            <Route path="/ospf" element={<OspfPage />} />
            <Route path="/experiments" element={<ExperimentsPage />} />
            <Route path="/events" element={<EventLogPage />} />
            <Route path="/reports" element={<ReportsPage />} />
            <Route path="/settings" element={<SettingsPage />} />
          </Routes>
        </main>
      </div>
    </div>
  );
};

export default App;
