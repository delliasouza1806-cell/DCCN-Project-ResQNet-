// ─── Enums ───────────────────────────────────────────────────────────────────

export enum DeviceType {
  Router = 'router',
  Switch = 'switch',
  Server = 'server',
  PC = 'pc',
  MultilayerSwitch = 'multilayer_switch',
}

export enum DeviceStatus {
  Up = 'up',
  Down = 'down',
  Unknown = 'unknown',
}

export enum LinkStatus {
  Up = 'up',
  Down = 'down',
  Degraded = 'degraded',
  Unknown = 'unknown',
}

export enum ExperimentType {
  E1_BASELINE = 'E1_BASELINE',
  E2_H1_LINK_FAIL = 'E2_H1_LINK_FAIL',
  E3_H3_LINK_FAIL = 'E3_H3_LINK_FAIL',
  E4_DUAL_FAILURE = 'E4_DUAL_FAILURE',
  E5_OSPF_CONVERGENCE = 'E5_OSPF_CONVERGENCE',
  E6_ACL_VERIFY = 'E6_ACL_VERIFY',
  E7_STATIC_ROUTING = 'E7_STATIC_ROUTING',
}

export enum ExperimentStatus {
  Idle = 'idle',
  Pending = 'pending',
  Running = 'running',
  Completed = 'completed',
  Failed = 'failed',
  Aborted = 'aborted',
}

export type ConnectionStatus = 'connected' | 'connecting' | 'disconnected' | 'offline';

export type SeverityLevel = 'info' | 'warning' | 'error' | 'critical';

// ─── Network Models ──────────────────────────────────────────────────────────

export interface NetworkInterface {
  name: string;
  ip_address: string;
  subnet_mask: string;
  status: DeviceStatus;
  description: string;
  speed: string;
  duplex: string;
}

export interface VLANInfo {
  id: number;
  name: string;
  subnet: string;
  gateway: string;
  ports: string[];
}

export interface NetworkDevice {
  name: string;
  device_type: DeviceType;
  model: string;
  status: DeviceStatus;
  interfaces: NetworkInterface[];
  vlans: VLANInfo[];
  router_id: string;
  hostname: string;
  management_ip: string;
}

export interface NetworkLink {
  id: string;
  source_device: string;
  source_interface: string;
  target_device: string;
  target_interface: string;
  subnet: string;
  status: LinkStatus;
  link_type: 'primary' | 'backup';
  ospf_cost: number;
  bandwidth: string;
}

export interface OSPFNeighbor {
  router_id: string;
  neighbor_id: string;
  state: string;
  interface: string;
  dead_time: string;
  address: string;
  priority: number;
}

export interface RoutingEntry {
  network: string;
  mask: string;
  next_hop: string;
  interface: string;
  protocol: string;
  metric: number;
  administrative_distance: number;
}

export interface NetworkTopology {
  devices: NetworkDevice[];
  links: NetworkLink[];
  ospf_neighbors: OSPFNeighbor[];
  timestamp: string;
}

// ─── Experiment Models ───────────────────────────────────────────────────────

export interface ExperimentStep {
  step_number: number;
  description: string;
  status: ExperimentStatus;
  output: string;
  started_at: string;
  completed_at: string;
}

export interface ExperimentResult {
  experiment_type: ExperimentType;
  title: string;
  description: string;
  status: ExperimentStatus;
  steps: ExperimentStep[];
  started_at: string;
  completed_at: string;
  success: boolean;
  metrics: Record<string, string | number>;
  summary: string;
}

// ─── Diagnostic Models ───────────────────────────────────────────────────────

export interface PingResult {
  source: string;
  destination: string;
  packets_sent: number;
  packets_received: number;
  packets_lost: number;
  loss_percent: number;
  rtt_min: number;
  rtt_avg: number;
  rtt_max: number;
  success: boolean;
  output: string;
}

export interface DiagnosticResult {
  test_type: string;
  target: string;
  success: boolean;
  response_time_ms: number;
  output: string;
  details: Record<string, string>;
}

// ─── Event Model ─────────────────────────────────────────────────────────────

export interface NetworkEvent {
  id: string;
  timestamp: string;
  severity: SeverityLevel;
  category: string;
  title: string;
  detail: string;
  source: string;
}

// ─── CLI ─────────────────────────────────────────────────────────────────────

export interface CLIResponse {
  device: string;
  command: string;
  output: string;
  success: boolean;
  timestamp: string;
}

export interface CommandEntry {
  device: string;
  command: string;
  output: string;
  timestamp: string;
  success: boolean;
}

// ─── PT Status ───────────────────────────────────────────────────────────────

export interface PTStatus {
  connected: boolean;
  mode: 'live' | 'offline';
  pkt_file: string;
  host: string;
  port: number;
  version: string;
}

// ─── Health ──────────────────────────────────────────────────────────────────

export interface HealthResponse {
  status: string;
  mode: string;
  version: string;
  uptime: number;
  pt_connected: boolean;
}

// ─── App State ───────────────────────────────────────────────────────────────

export interface AppState {
  connectionStatus: ConnectionStatus;
  mode: 'live' | 'offline';
  topology: NetworkTopology | null;
  events: NetworkEvent[];
  experiments: Record<ExperimentType, ExperimentResult | null>;
}

// ─── API Response Wrapper ────────────────────────────────────────────────────

export interface ApiResponse<T> {
  success: boolean;
  data: T;
  error?: string;
}
