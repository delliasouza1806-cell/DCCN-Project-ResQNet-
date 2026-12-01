import type {
  HealthResponse,
  NetworkTopology,
  NetworkDevice,
  PingResult,
  DiagnosticResult,
  OSPFNeighbor,
  RoutingEntry,
  NetworkInterface,
  ExperimentType,
  ExperimentResult,
  CLIResponse,
  NetworkEvent,
  PTStatus,
} from '../types/network';

class ApiError extends Error {
  status: number;
  constructor(message: string, status: number) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
  }
}

class ApiClient {
  private baseUrl: string;

  constructor() {
    this.baseUrl = import.meta.env.VITE_API_URL || '/api';
  }

  private async request<T>(path: string, options: RequestInit = {}): Promise<T> {
    const url = `${this.baseUrl}${path}`;
    const headers: HeadersInit = {
      'Content-Type': 'application/json',
      ...options.headers,
    };

    try {
      const response = await fetch(url, { ...options, headers });
      if (!response.ok) {
        const errorBody = await response.text().catch(() => 'Unknown error');
        throw new ApiError(
          `API Error ${response.status}: ${errorBody}`,
          response.status
        );
      }
      return await response.json();
    } catch (error) {
      if (error instanceof ApiError) throw error;
      throw new ApiError(
        `Network error: ${error instanceof Error ? error.message : 'Unknown'}`,
        0
      );
    }
  }

  // ─── Health ──────────────────────────────────────────────────────────

  async getHealth(): Promise<HealthResponse> {
    return this.request<HealthResponse>('/health');
  }

  // ─── Topology ────────────────────────────────────────────────────────

  async getTopology(): Promise<NetworkTopology> {
    return this.request<NetworkTopology>('/topology');
  }

  async getDevices(): Promise<NetworkDevice[]> {
    return this.request<NetworkDevice[]>('/topology/devices');
  }

  async getDevice(name: string): Promise<NetworkDevice> {
    return this.request<NetworkDevice>(`/topology/devices/${encodeURIComponent(name)}`);
  }

  // ─── Diagnostics ────────────────────────────────────────────────────

  async postPing(source: string, destination: string, count: number = 4): Promise<PingResult> {
    return this.request<PingResult>('/diagnostics/ping', {
      method: 'POST',
      body: JSON.stringify({ source, destination, count }),
    });
  }

  async postDns(hostname: string): Promise<DiagnosticResult> {
    return this.request<DiagnosticResult>('/diagnostics/dns', {
      method: 'POST',
      body: JSON.stringify({ hostname }),
    });
  }

  async postHttp(url: string): Promise<DiagnosticResult> {
    return this.request<DiagnosticResult>('/diagnostics/http', {
      method: 'POST',
      body: JSON.stringify({ url }),
    });
  }

  // ─── OSPF & Routing ─────────────────────────────────────────────────

  async getOspfNeighbors(): Promise<OSPFNeighbor[]> {
    return this.request<OSPFNeighbor[]>('/ospf/neighbors');
  }

  async getRoutingTable(device: string): Promise<RoutingEntry[]> {
    return this.request<RoutingEntry[]>(`/routing/${encodeURIComponent(device)}`);
  }

  async getInterfaces(device: string): Promise<NetworkInterface[]> {
    return this.request<NetworkInterface[]>(`/interfaces/${encodeURIComponent(device)}`);
  }

  async getAcl(device: string): Promise<{ device: string; acl_entries: string[] }> {
    return this.request(`/acl/${encodeURIComponent(device)}`);
  }

  // ─── Experiments ─────────────────────────────────────────────────────

  async getExperiments(): Promise<Record<string, ExperimentResult | null>> {
    return this.request('/experiments');
  }

  async startExperiment(
    type: ExperimentType,
    confirmation: boolean = true
  ): Promise<ExperimentResult> {
    return this.request<ExperimentResult>(`/experiments/${type}/start`, {
      method: 'POST',
      body: JSON.stringify({ confirmation }),
    });
  }

  async abortExperiment(type: ExperimentType): Promise<{ message: string }> {
    return this.request(`/experiments/${type}/abort`, { method: 'POST' });
  }

  async getExperimentStatus(type: ExperimentType): Promise<ExperimentResult> {
    return this.request<ExperimentResult>(`/experiments/${type}/status`);
  }

  async getExperimentResults(type: ExperimentType): Promise<ExperimentResult> {
    return this.request<ExperimentResult>(`/experiments/${type}/results`);
  }

  // ─── CLI ─────────────────────────────────────────────────────────────

  async executeCli(device: string, command: string): Promise<CLIResponse> {
    return this.request<CLIResponse>('/cli/execute', {
      method: 'POST',
      body: JSON.stringify({ device, command }),
    });
  }

  // ─── Events ──────────────────────────────────────────────────────────

  async getEvents(count: number = 50): Promise<NetworkEvent[]> {
    return this.request<NetworkEvent[]>(`/events?count=${count}`);
  }

  connectEventStream(): EventSource {
    const url = `${this.baseUrl}/events/stream`;
    return new EventSource(url);
  }

  // ─── PT Connection ──────────────────────────────────────────────────

  async connectPT(host?: string, port?: number, pktFile?: string): Promise<PTStatus> {
    return this.request<PTStatus>('/pt/connect', {
      method: 'POST',
      body: JSON.stringify({ host, port, pkt_file: pktFile }),
    });
  }

  async disconnectPT(): Promise<{ message: string }> {
    return this.request('/pt/disconnect', { method: 'POST' });
  }

  async getPTStatus(): Promise<PTStatus> {
    return this.request<PTStatus>('/pt/status');
  }

  // ─── Reports ─────────────────────────────────────────────────────────

  async exportReport(format: 'json' | 'csv' = 'json'): Promise<Blob> {
    const url = `${this.baseUrl}/reports/export?format=${format}`;
    const response = await fetch(url);
    if (!response.ok) throw new ApiError('Failed to export report', response.status);
    return response.blob();
  }
}

export const api = new ApiClient();
export { ApiError };
