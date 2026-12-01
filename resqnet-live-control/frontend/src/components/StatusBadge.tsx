import React from 'react';
import type { DeviceStatus, LinkStatus, ExperimentStatus, SeverityLevel } from '../types/network';

type BadgeVariant = DeviceStatus | LinkStatus | ExperimentStatus | SeverityLevel | string;

interface StatusBadgeProps {
  status: BadgeVariant;
  size?: 'sm' | 'md';
  pulse?: boolean;
}

const colorMap: Record<string, string> = {
  // Device / Link status
  up: 'bg-emerald-500/20 text-emerald-400 border-emerald-500/30',
  down: 'bg-red-500/20 text-red-400 border-red-500/30',
  degraded: 'bg-orange-500/20 text-orange-400 border-orange-500/30',
  unknown: 'bg-gray-500/20 text-gray-400 border-gray-500/30',

  // Experiment status
  idle: 'bg-gray-500/20 text-gray-400 border-gray-500/30',
  pending: 'bg-blue-500/20 text-blue-400 border-blue-500/30',
  running: 'bg-cyan-500/20 text-cyan-400 border-cyan-500/30',
  completed: 'bg-emerald-500/20 text-emerald-400 border-emerald-500/30',
  failed: 'bg-red-500/20 text-red-400 border-red-500/30',
  aborted: 'bg-orange-500/20 text-orange-400 border-orange-500/30',

  // Severity
  info: 'bg-blue-500/20 text-blue-400 border-blue-500/30',
  warning: 'bg-orange-500/20 text-orange-400 border-orange-500/30',
  error: 'bg-red-500/20 text-red-400 border-red-500/30',
  critical: 'bg-red-600/20 text-red-300 border-red-600/30',

  // Connection
  connected: 'bg-emerald-500/20 text-emerald-400 border-emerald-500/30',
  connecting: 'bg-yellow-500/20 text-yellow-400 border-yellow-500/30',
  disconnected: 'bg-red-500/20 text-red-400 border-red-500/30',
  offline: 'bg-gray-500/20 text-gray-400 border-gray-500/30',
};

export const StatusBadge: React.FC<StatusBadgeProps> = ({ status, size = 'sm', pulse = false }) => {
  const colors = colorMap[status] || colorMap['unknown'];
  const sizeClasses = size === 'sm' ? 'px-2 py-0.5 text-xs' : 'px-3 py-1 text-sm';

  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full border font-medium uppercase tracking-wider ${colors} ${sizeClasses}`}
    >
      {pulse && (
        <span className="relative flex h-2 w-2">
          <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-current opacity-75" />
          <span className="relative inline-flex h-2 w-2 rounded-full bg-current" />
        </span>
      )}
      {status}
    </span>
  );
};
