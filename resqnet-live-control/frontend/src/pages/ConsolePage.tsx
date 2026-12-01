import React, { useState } from 'react';
import { Terminal, Play, ShieldAlert, Trash2 } from 'lucide-react';
import { api } from '../services/api';
import { Card } from '../components/Card';
import type { CommandEntry } from '../types/network';

const DEVICES = ['R-CORE', 'R-CTRL', 'R-H1', 'R-H2', 'R-H3', 'R-AMB'];

const PRESET_COMMANDS = [
  'show ip route',
  'show ip ospf neighbor',
  'show ip interface brief',
  'show running-config',
  'show vlan brief',
  'show access-lists',
];

function classifyClientSide(cmd: string): { label: string; color: string } {
  const lower = cmd.trim().toLowerCase();
  if (lower.startsWith('show ') || lower.startsWith('ping ')) {
    return { label: 'READ-ONLY', color: 'text-emerald-400 border-emerald-500/30 bg-emerald-500/10' };
  }
  if (lower.startsWith('traceroute')) {
    return { label: 'NON-DISRUPTIVE', color: 'text-amber-400 border-amber-500/30 bg-amber-500/10' };
  }
  return { label: 'DISRUPTIVE / GUARDED', color: 'text-red-400 border-red-500/30 bg-red-500/10' };
}

const ConsolePage: React.FC = () => {
  const [device, setDevice] = useState('R-CORE');
  const [command, setCommand] = useState('show ip ospf neighbor');
  const [history, setHistory] = useState<CommandEntry[]>([]);
  const [running, setRunning] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const safety = classifyClientSide(command);

  const runCommand = async (cmdToRun?: string) => {
    const activeCmd = (cmdToRun ?? command).trim();
    if (!activeCmd) return;
    setRunning(true);
    setError(null);
    try {
      const res = await api.executeCli(device, activeCmd);
      setHistory((prev) => [
        {
          device: res.device,
          command: res.command,
          output: res.output,
          timestamp: res.timestamp,
          success: res.success,
        },
        ...prev.slice(0, 19),
      ]);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'CLI execution failed');
    } finally {
      setRunning(false);
    }
  };

  return (
    <div className="space-y-6">
      <Card title="IOS CLI Console (Safety-Validated)" icon={Terminal} accent="cyan">
        <div className="space-y-4">
          <div className="flex flex-wrap items-center gap-3">
            <select
              value={device}
              onChange={(e) => setDevice(e.target.value)}
              className="px-3 py-2 rounded-lg bg-noc-bg border border-noc-border text-sm text-gray-200 font-mono"
            >
              {DEVICES.map((d) => (
                <option key={d} value={d}>
                  {d}
                </option>
              ))}
            </select>

            <input
              type="text"
              value={command}
              onChange={(e) => setCommand(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && runCommand()}
              placeholder="Enter Cisco IOS command..."
              className="flex-1 min-w-[260px] px-3 py-2 rounded-lg bg-noc-bg border border-noc-border text-sm text-gray-100 font-mono focus:outline-none focus:border-accent-cyan"
            />

            <span className={`px-2.5 py-1 rounded border text-xs font-semibold ${safety.color}`}>
              {safety.label}
            </span>

            <button
              onClick={() => runCommand()}
              disabled={running}
              className="flex items-center gap-2 px-4 py-2 rounded-lg bg-accent-cyan text-gray-950 font-semibold text-sm hover:bg-cyan-400 disabled:opacity-50"
            >
              <Play size={14} />
              {running ? 'Running...' : 'Execute'}
            </button>
          </div>

          {/* Preset Buttons */}
          <div className="flex flex-wrap gap-2">
            {PRESET_COMMANDS.map((preset) => (
              <button
                key={preset}
                onClick={() => {
                  setCommand(preset);
                  runCommand(preset);
                }}
                className="px-2.5 py-1 rounded bg-noc-bg border border-noc-border hover:border-accent-cyan/50 text-xs font-mono text-gray-300"
              >
                {preset}
              </button>
            ))}
          </div>

          {error && (
            <div className="flex items-center gap-2 p-3 rounded-lg bg-red-500/10 border border-red-500/30 text-red-300 text-xs">
              <ShieldAlert size={16} />
              <span>{error}</span>
            </div>
          )}
        </div>
      </Card>

      {/* Terminal Output Panel */}
      <Card
        title="Command Output History"
        icon={Terminal}
        accent="green"
      >
        <div className="flex justify-end mb-2">
          <button
            onClick={() => setHistory([])}
            className="flex items-center gap-1 text-xs text-gray-400 hover:text-gray-200"
          >
            <Trash2 size={12} /> Clear Output
          </button>
        </div>

        <div className="bg-[#050811] border border-noc-border rounded-lg p-4 font-mono text-xs space-y-4 max-h-[460px] overflow-y-auto">
          {history.length === 0 ? (
            <p className="text-gray-500">
              Select a device and click Execute or choose a preset command above.
            </p>
          ) : (
            history.map((entry, idx) => (
              <div key={idx} className="border-b border-noc-border/60 pb-3 last:border-none">
                <div className="text-cyan-400 mb-1">
                  {entry.device}# {entry.command}
                </div>
                <pre className="text-emerald-400 whitespace-pre-wrap leading-relaxed">
                  {entry.output}
                </pre>
              </div>
            ))
          )}
        </div>
      </Card>
    </div>
  );
};

export default ConsolePage;

