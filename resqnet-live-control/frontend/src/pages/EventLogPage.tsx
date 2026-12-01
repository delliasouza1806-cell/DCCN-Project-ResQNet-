import React, { useState } from 'react';
import { ScrollText, Trash2 } from 'lucide-react';
import { useEventStream } from '../hooks/useEventStream';
import { Card } from '../components/Card';
import { StatusBadge } from '../components/StatusBadge';

const EventLogPage: React.FC = () => {
  const { events, clearEvents } = useEventStream();
  const [severityFilter, setSeverityFilter] = useState<string>('all');
  const [categoryFilter, setCategoryFilter] = useState<string>('all');

  const categories = Array.from(new Set(events.map((e) => e.category)));
  const filtered = events.filter((ev) => {
    if (severityFilter !== 'all' && ev.severity !== severityFilter) return false;
    if (categoryFilter !== 'all' && ev.category !== categoryFilter) return false;
    return true;
  });

  return (
    <Card title="Real-Time Event Log (SSE)" icon={ScrollText} accent="cyan">
      <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
        <div className="flex flex-wrap items-center gap-2">
          {['all', 'info', 'warning', 'error', 'critical'].map((sev) => (
            <button
              key={sev}
              onClick={() => setSeverityFilter(sev)}
              className={`px-3 py-1 rounded-lg text-xs font-medium uppercase border ${
                severityFilter === sev
                  ? 'bg-accent-cyan/20 border-accent-cyan text-accent-cyan'
                  : 'bg-noc-bg border-noc-border text-gray-400 hover:text-gray-200'
              }`}
            >
              {sev}
            </button>
          ))}
        </div>

        <div className="flex items-center gap-2">
          <select
            value={categoryFilter}
            onChange={(e) => setCategoryFilter(e.target.value)}
            className="px-3 py-1.5 rounded-lg bg-noc-bg border border-noc-border text-xs text-gray-200"
          >
            <option value="all">All Categories</option>
            {categories.map((cat) => (
              <option key={cat} value={cat}>
                {cat}
              </option>
            ))}
          </select>

          <button
            onClick={clearEvents}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-noc-bg border border-noc-border text-xs text-gray-300 hover:border-red-500/40"
          >
            <Trash2 size={12} /> Clear
          </button>
        </div>
      </div>

      <div className="overflow-x-auto max-h-[520px] overflow-y-auto">
        <table className="w-full text-xs text-left">
          <thead className="text-gray-400 border-b border-noc-border sticky top-0 bg-noc-card">
            <tr>
              <th className="py-2.5">Timestamp</th>
              <th className="py-2.5">Severity</th>
              <th className="py-2.5">Category</th>
              <th className="py-2.5">Source</th>
              <th className="py-2.5">Title</th>
              <th className="py-2.5">Detail</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-noc-border/50">
            {filtered.map((ev) => (
              <tr key={ev.id} className="text-gray-300">
                <td className="py-2 font-mono text-gray-500 whitespace-nowrap pr-3">
                  {new Date(ev.timestamp).toLocaleTimeString()}
                </td>
                <td className="py-2 pr-3">
                  <StatusBadge status={ev.severity} />
                </td>
                <td className="py-2 uppercase text-gray-400 pr-3">{ev.category}</td>
                <td className="py-2 font-mono text-accent-cyan pr-3">{ev.source}</td>
                <td className="py-2 font-medium text-gray-200 pr-3">{ev.title}</td>
                <td className="py-2 text-gray-400">{ev.detail}</td>
              </tr>
            ))}
            {filtered.length === 0 && (
              <tr>
                <td colSpan={6} className="py-8 text-center text-gray-500">
                  No matching events.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </Card>
  );
};

export default EventLogPage;

