import React from 'react';
import { AlertCircle, AlertTriangle, Info, XCircle } from 'lucide-react';
import type { NetworkEvent, SeverityLevel } from '../types/network';

interface EventFeedProps {
  events: NetworkEvent[];
  maxItems?: number;
  compact?: boolean;
}

const severityConfig: Record<SeverityLevel, { icon: React.FC<{ size?: number; className?: string }>; color: string; bg: string }> = {
  info: { icon: Info, color: 'text-blue-400', bg: 'bg-blue-500/10' },
  warning: { icon: AlertTriangle, color: 'text-orange-400', bg: 'bg-orange-500/10' },
  error: { icon: AlertCircle, color: 'text-red-400', bg: 'bg-red-500/10' },
  critical: { icon: XCircle, color: 'text-red-300', bg: 'bg-red-600/10' },
};

function formatTimestamp(ts: string): string {
  try {
    const date = new Date(ts);
    return date.toLocaleTimeString('en-GB', {
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit',
    });
  } catch {
    return ts;
  }
}

export const EventFeed: React.FC<EventFeedProps> = ({
  events,
  maxItems = 50,
  compact = false,
}) => {
  const displayEvents = events.slice(0, maxItems);

  if (displayEvents.length === 0) {
    return (
      <div className="flex items-center justify-center py-8 text-gray-500 text-sm">
        No events recorded
      </div>
    );
  }

  return (
    <div className="space-y-1 overflow-y-auto max-h-[400px]">
      {displayEvents.map((event, idx) => {
        const config = severityConfig[event.severity] || severityConfig.info;
        const IconComponent = config.icon;
        return (
          <div
            key={event.id || idx}
            className={`flex items-start gap-3 px-3 py-2 rounded-lg hover:bg-white/5 transition-colors ${config.bg}`}
          >
            <IconComponent size={16} className={`${config.color} mt-0.5 shrink-0`} />
            <div className="flex-1 min-w-0">
              <div className="flex items-center gap-2">
                <span className="text-xs text-gray-500 font-mono">
                  {formatTimestamp(event.timestamp)}
                </span>
                {!compact && (
                  <span className="text-xs text-gray-600 uppercase tracking-wider">
                    {event.category}
                  </span>
                )}
              </div>
              <p className="text-sm text-gray-200 truncate">{event.title}</p>
              {!compact && event.detail && (
                <p className="text-xs text-gray-500 truncate mt-0.5">
                  {event.detail}
                </p>
              )}
            </div>
          </div>
        );
      })}
    </div>
  );
};
