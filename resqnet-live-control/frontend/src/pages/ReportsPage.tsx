import React, { useEffect, useState } from 'react';
import { Download, FileBarChart } from 'lucide-react';
import { api } from '../services/api';
import { Card } from '../components/Card';
import { StatusBadge } from '../components/StatusBadge';
import type { ExperimentResult } from '../types/network';

const ReportsPage: React.FC = () => {
  const [experiments, setExperiments] = useState<Record<string, ExperimentResult | null>>({});

  useEffect(() => {
    api
      .getExperiments()
      .then(setExperiments)
      .catch(() => {});
  }, []);

  const handleExport = async (format: 'json' | 'csv') => {
    const blob = await api.exportReport(format);
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `resqnet_report.${format}`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const entries = Object.entries(experiments);
  const completed = entries.filter(([, r]) => r?.status === 'completed').length;
  const failed = entries.filter(([, r]) => r?.status === 'failed').length;

  return (
    <div className="space-y-6">
      <Card title="Experiment Reports & Export" icon={FileBarChart} accent="cyan">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div className="flex gap-6 text-sm">
            <div>
              <p className="text-xs text-gray-400">Total Scenarios</p>
              <p className="text-xl font-bold text-gray-100">{entries.length}</p>
            </div>
            <div>
              <p className="text-xs text-gray-400">Completed</p>
              <p className="text-xl font-bold text-emerald-400">{completed}</p>
            </div>
            <div>
              <p className="text-xs text-gray-400">Failed</p>
              <p className="text-xl font-bold text-red-400">{failed}</p>
            </div>
          </div>

          <div className="flex gap-3">
            <button
              onClick={() => handleExport('json')}
              className="flex items-center gap-2 px-4 py-2 rounded-lg bg-accent-cyan text-gray-950 font-semibold text-sm hover:bg-cyan-400"
            >
              <Download size={14} /> Export JSON
            </button>
            <button
              onClick={() => handleExport('csv')}
              className="flex items-center gap-2 px-4 py-2 rounded-lg bg-noc-bg border border-noc-border text-gray-200 text-sm hover:border-accent-cyan"
            >
              <Download size={14} /> Export CSV
            </button>
          </div>
        </div>
      </Card>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {entries.map(([key, res]) => (
          <Card key={key} title={res?.title || key} accent="blue">
            {res ? (
              <div className="space-y-2 text-xs">
                <div className="flex items-center justify-between">
                  <span className="text-gray-400">Status</span>
                  <StatusBadge status={res.status} />
                </div>
                <p className="text-gray-300">{res.summary}</p>
                {Object.keys(res.metrics).length > 0 && (
                  <pre className="p-2 rounded bg-noc-bg border border-noc-border font-mono text-cyan-300 overflow-x-auto">
                    {JSON.stringify(res.metrics, null, 2)}
                  </pre>
                )}
              </div>
            ) : (
              <p className="text-xs text-gray-500">Not executed in this session yet.</p>
            )}
          </Card>
        ))}
      </div>
    </div>
  );
};

export default ReportsPage;

