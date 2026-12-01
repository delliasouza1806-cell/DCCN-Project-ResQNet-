import React, { useEffect, useState } from 'react';
import { FlaskConical, Play, Square, CheckCircle2, Clock } from 'lucide-react';
import { api } from '../services/api';
import { Card } from '../components/Card';
import { StatusBadge } from '../components/StatusBadge';
import { Modal } from '../components/Modal';
import { ExperimentType, type ExperimentResult } from '../types/network';

interface ExpMeta {
  type: ExperimentType;
  title: string;
  description: string;
  disruptive: boolean;
  impact: string;
}

const EXPERIMENT_CATALOG: ExpMeta[] = [
  {
    type: ExperimentType.E1_BASELINE,
    title: 'E1: Baseline Connectivity',
    description: 'Verify all-to-all reachability, DHCP, DNS, and HTTP portal access.',
    disruptive: false,
    impact: 'Read-only verification across sites.',
  },
  {
    type: ExperimentType.E2_H1_LINK_FAIL,
    title: 'E2: H1 Primary Link Failure',
    description: 'Shut down CORE–H1 primary link and verify OSPF failover via H1–H2 backup.',
    disruptive: true,
    impact: 'Temporarily shuts down CORE–H1 primary link and creates a .pkt backup first.',
  },
  {
    type: ExperimentType.E3_H3_LINK_FAIL,
    title: 'E3: H3 Primary Link Failure',
    description: 'Shut down CORE–H3 primary link and verify OSPF failover via H3–CTRL backup.',
    disruptive: true,
    impact: 'Temporarily shuts down CORE–H3 primary link and creates a .pkt backup first.',
  },
  {
    type: ExperimentType.E4_DUAL_FAILURE,
    title: 'E4: Dual Primary Link Failure',
    description: 'Simultaneously shut down CORE–H1 and CORE–H3 primary links.',
    disruptive: true,
    impact: 'Disrupts both H1 and H3 primary links simultaneously after creating a .pkt backup.',
  },
  {
    type: ExperimentType.E5_OSPF_CONVERGENCE,
    title: 'E5: OSPF Convergence Timing',
    description: 'Compare default OSPF timers (10s/40s) vs tuned timers (1s/4s).',
    disruptive: true,
    impact: 'Modifies OSPF hello/dead timers temporarily and triggers a controlled failover.',
  },
  {
    type: ExperimentType.E6_ACL_VERIFY,
    title: 'E6: ACL Security Verification',
    description: 'Verify permitted clinical flows succeed and Ambulance->Admin/Nurses flows are denied.',
    disruptive: false,
    impact: 'Non-disruptive ACL inspection and ping verification.',
  },
  {
    type: ExperimentType.E7_STATIC_ROUTING,
    title: 'E7: OSPF vs Static Routing',
    description: 'Compare dynamic OSPF rerouting against static routing behaviour under failure.',
    disruptive: true,
    impact: 'Evaluates static routing behaviour under primary link failure.',
  },
];

const ExperimentsPage: React.FC = () => {
  const [results, setResults] = useState<Record<string, ExperimentResult | null>>({});
  const [pendingExp, setPendingExp] = useState<ExpMeta | null>(null);
  const [selectedExp, setSelectedExp] = useState<ExperimentType>(ExperimentType.E1_BASELINE);

  const fetchAll = () => {
    api
      .getExperiments()
      .then(setResults)
      .catch(() => {});
  };

  useEffect(() => {
    fetchAll();
    const id = setInterval(fetchAll, 1500);
    return () => clearInterval(id);
  }, []);

  const handleStart = async (meta: ExpMeta) => {
    setPendingExp(null);
    setSelectedExp(meta.type);
    await api.startExperiment(meta.type, true);
    fetchAll();
  };

  const handleAbort = async (type: ExperimentType) => {
    await api.abortExperiment(type);
    fetchAll();
  };

  const activeResult = results[selectedExp];

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
        {EXPERIMENT_CATALOG.map((meta) => {
          const res = results[meta.type];
          const status = res?.status ?? 'idle';
          const isRunning = status === 'running';

          return (
            <Card
              key={meta.type}
              title={meta.title}
              icon={FlaskConical}
              accent={meta.disruptive ? 'orange' : 'cyan'}
            >
              <div className="space-y-3">
                <p className="text-xs text-gray-400 min-h-[32px]">{meta.description}</p>
                <div className="flex items-center justify-between">
                  <StatusBadge status={status} pulse={isRunning} />
                  <span className="text-[11px] text-gray-500">
                    {meta.disruptive ? 'Requires Confirmation' : 'Non-Disruptive'}
                  </span>
                </div>

                <div className="flex items-center gap-2 pt-2">
                  {!isRunning ? (
                    <button
                      onClick={() =>
                        meta.disruptive ? setPendingExp(meta) : handleStart(meta)
                      }
                      className="flex-1 flex items-center justify-center gap-1.5 px-3 py-2 rounded-lg bg-accent-cyan text-gray-950 font-semibold text-xs hover:bg-cyan-400"
                    >
                      <Play size={13} /> Run Experiment
                    </button>
                  ) : (
                    <button
                      onClick={() => handleAbort(meta.type)}
                      className="flex-1 flex items-center justify-center gap-1.5 px-3 py-2 rounded-lg bg-red-500/20 border border-red-500/40 text-red-300 font-semibold text-xs hover:bg-red-500/30"
                    >
                      <Square size={13} /> Abort
                    </button>
                  )}
                  <button
                    onClick={() => setSelectedExp(meta.type)}
                    className="px-3 py-2 rounded-lg bg-noc-bg border border-noc-border text-xs text-gray-300 hover:border-accent-cyan"
                  >
                    Details
                  </button>
                </div>
              </div>
            </Card>
          );
        })}
      </div>

      {/* Selected Experiment Progress & Results */}
      {activeResult && (
        <Card
          title={`Execution Details — ${activeResult.title}`}
          icon={FlaskConical}
          accent="green"
        >
          <div className="space-y-4">
            <div className="flex items-center justify-between text-xs">
              <span className="text-gray-400">{activeResult.summary}</span>
              <StatusBadge status={activeResult.status} pulse={activeResult.status === 'running'} />
            </div>

            <div className="space-y-2">
              {activeResult.steps.map((step) => (
                <div
                  key={step.step_number}
                  className="flex items-start gap-3 p-2.5 rounded-lg bg-noc-bg border border-noc-border text-xs"
                >
                  {step.status === 'completed' ? (
                    <CheckCircle2 size={16} className="text-emerald-400 shrink-0 mt-0.5" />
                  ) : (
                    <Clock size={16} className="text-gray-500 shrink-0 mt-0.5" />
                  )}
                  <div className="flex-1">
                    <p className="text-gray-200 font-medium">
                      Step {step.step_number}: {step.description}
                    </p>
                    {step.output && (
                      <p className="text-gray-400 font-mono mt-1">{step.output}</p>
                    )}
                  </div>
                </div>
              ))}
            </div>

            {Object.keys(activeResult.metrics).length > 0 && (
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 pt-2">
                {Object.entries(activeResult.metrics).map(([k, v]) => (
                  <div key={k} className="p-3 rounded-lg bg-noc-bg border border-noc-border">
                    <p className="text-[11px] uppercase text-gray-500">{k.replace(/_/g, ' ')}</p>
                    <p className="text-sm font-mono text-accent-cyan font-semibold mt-1">
                      {String(v)}
                    </p>
                  </div>
                ))}
              </div>
            )}
          </div>
        </Card>
      )}

      <Modal
        open={pendingExp !== null}
        title={pendingExp ? `Confirm ${pendingExp.title}` : 'Confirm Experiment'}
        message={
          pendingExp
            ? `${pendingExp.impact} Continue?`
            : ''
        }
        confirmLabel="Run Experiment"
        variant="warning"
        onConfirm={() => pendingExp && handleStart(pendingExp)}
        onCancel={() => setPendingExp(null)}
      />
    </div>
  );
};

export default ExperimentsPage;

