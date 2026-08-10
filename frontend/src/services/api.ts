const API_BASE = (import.meta as { env?: { VITE_API_BASE?: string } }).env?.VITE_API_BASE || "http://127.0.0.1:8000";

async function fetchJSON<T>(url: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${url}`, {
    ...options,
    headers: { "Content-Type": "application/json", ...options?.headers },
  });
  const json = await res.json().catch(() => ({}));
  if (!res.ok) {
    const detail = (json as { detail?: string }).detail;
    throw new Error(detail || `API error: ${res.status} ${res.statusText}`);
  }
  return json as T;
}

// Types based on expected API responses
export interface RiskSummary {
  total_records?: number;
  latest_snapshot?: PipeSnapshot[];
  risk_distribution?: Record<string, number>;
  trend_summary?: TrendEntry[];
  [key: string]: unknown;
}

export interface PipeSnapshot {
  Pipe_ID?: string;
  pipe_id?: string;
  Risk_Level?: string;
  risk_level?: string;
  Leak_Probability?: number;
  leak_probability?: number;
  Evaluated_At?: string;
  evaluated_at?: string;
  [key: string]: unknown;
}

export interface TrendEntry {
  date?: string;
  timestamp?: string;
  pipe_id?: string;
  Pipe_ID?: string;
  probability?: number;
  Leak_Probability?: number;
  risk_level?: string;
  Risk_Level?: string;
  [key: string]: unknown;
}

export interface PipeDetail {
  pipe_id?: string;
  Pipe_ID?: string;
  risk_level?: string;
  Risk_Level?: string;
  leak_probability?: number;
  Leak_Probability?: number;
  health_score?: number;
  health_state?: string;
  burst_risk?: string | boolean;
  burst_risk_reason?: string;
  pressure?: number;
  flow?: number;
  demand?: number;
  temperature?: number | null;
  pressure_stats?: { avg?: number; min?: number; max?: number; max_timestamp?: string };
  flow_stats?: { avg?: number; min?: number; max?: number; max_timestamp?: string };
  recommended_action?: string;
  urgency?: string;
  recent_history?: Record<string, unknown>[];
  latest_evaluation_time?: string;
  high_pressure_time?: string;
  [key: string]: unknown;
}

export interface PredictionPayload {
  Pipe_ID: string;
  Location: string;
  Pressure: number;
  Flow: number;
  Demand: number;
  Hour_of_Day: number;
  Pressure_Change: number;
  Flow_Change: number;
  Pressure_RollingMean: number;
  Pressure_RollingStd: number;
  Flow_RollingMean: number;
  Pressure_Demand_Ratio: number;
}

export interface PredictionResult {
  prediction?: string;
  leak?: boolean | string;
  risk_level?: string;
  Risk_Level?: string;
  probability?: number;
  Leak_Probability?: number;
  maintenance_timing?: string;
  suggested_action?: string;
  [key: string]: unknown;
}

export interface Alert {
  pipe_id?: string;
  message?: string;
  severity?: string;
  timestamp?: string;
  [key: string]: unknown;
}

// API functions
export const api = {
  getRiskSummary: async (): Promise<RiskSummary> => {
    const raw = await fetchJSON<Record<string, unknown>>("/risk-summary");
    const latestRaw = (raw.latest_snapshot as Record<string, unknown>[] | undefined) || [];

    const latest_snapshot = latestRaw.map((row) => {
      const leakProb = Number(
        row.Leak_Probability ?? row.leak_probability ?? row.Probability ?? row.probability ?? 0
      );
      return {
        ...row,
        Pipe_ID: (row.Pipe_ID || row.pipe_id || "Unknown") as string,
        Risk_Level: ((row.Risk_Level || row.risk_level || "LOW") as string).toUpperCase(),
        Leak_Probability: leakProb,
        Evaluated_At: (row.Evaluated_At || row.evaluated_at || "") as string,
      };
    });

    const trendRaw = (raw.trend_summary as TrendEntry[] | undefined) || [];
    const pipeTrendsRaw = (raw.pipe_trends as Record<string, unknown>[] | undefined) || [];

    const trend_summary: TrendEntry[] = trendRaw.length
      ? trendRaw
      : pipeTrendsRaw.length
        ? pipeTrendsRaw.map((t) => ({
            pipe_id: (t.pipe_id || t.Pipe_ID || "Unknown") as string,
            probability: Number(t.avg_probability ?? t.probability ?? 0),
            timestamp: new Date().toISOString(),
          }))
        : latest_snapshot.map((row) => ({
            pipe_id: (row.Pipe_ID || row.pipe_id || "Unknown") as string,
            probability: Number(row.Leak_Probability ?? 0),
            timestamp: (row.Evaluated_At || "") as string,
          }));

    return {
      ...raw,
      total_records: Number(raw.total_records ?? raw.count ?? latest_snapshot.length),
      latest_snapshot,
      trend_summary,
      risk_distribution: (raw.risk_distribution as Record<string, number> | undefined) || {},
    };
  },
  getPipeDetails: async (pipeId: string): Promise<PipeDetail> => {
    const raw = await fetchJSON<Record<string, unknown>>(`/pipe-details/${pipeId}`);
    const current = (raw.current as Record<string, unknown> | undefined) || {};
    const latestSensor = (raw.latest_sensor as Record<string, unknown> | undefined) || {};
    const pressureStatsRaw = (raw.pressure_stats as Record<string, unknown> | undefined) || {};
    const flowStatsRaw = (raw.flow_stats as Record<string, unknown> | undefined) || {};
    const history = (raw.history as Record<string, unknown>[] | undefined) || [];

    return {
      ...raw,
      Pipe_ID: (raw.pipe_id || raw.Pipe_ID || pipeId) as string,
      pipe_id: (raw.pipe_id || raw.Pipe_ID || pipeId) as string,
      risk_level: ((current.risk_level || raw.risk_level || raw.Risk_Level || "LOW") as string).toUpperCase(),
      leak_probability: Number(current.probability ?? raw.leak_probability ?? raw.Leak_Probability ?? 0),
      recommended_action: (current.recommended_action || raw.recommended_action || "") as string,
      latest_evaluation_time: (current.evaluated_at || raw.latest_evaluation_time || "") as string,
      health_state: (raw.pipe_health || raw.health_state || raw.health_score || "UNKNOWN") as string,
      burst_risk: (raw.burst_risk || "LOW") as string,
      burst_risk_reason: (raw.burst_reason || raw.burst_risk_reason || "") as string,
      pressure: Number(latestSensor.pressure ?? raw.pressure ?? 0),
      flow: Number(latestSensor.flow ?? raw.flow ?? 0),
      demand: Number(latestSensor.demand ?? raw.demand ?? 0),
      temperature: (latestSensor.temperature as number | null | undefined) ?? (raw.temperature as number | null | undefined) ?? null,
      location: (raw.location || latestSensor.location || "Unknown") as string,
      pressure_stats: {
        avg: Number(pressureStatsRaw.avg ?? 0),
        min: Number(pressureStatsRaw.min ?? 0),
        max: Number(pressureStatsRaw.max ?? 0),
        max_timestamp: (pressureStatsRaw.max_timestamp || pressureStatsRaw.max_time || "") as string,
      },
      flow_stats: {
        avg: Number(flowStatsRaw.avg ?? 0),
        min: Number(flowStatsRaw.min ?? 0),
        max: Number(flowStatsRaw.max ?? 0),
        max_timestamp: (flowStatsRaw.max_timestamp || flowStatsRaw.max_time || "") as string,
      },
      high_pressure_time: (pressureStatsRaw.max_timestamp || pressureStatsRaw.max_time || "") as string,
      recent_history: history,
      temperature_note: (raw.temperature_note || "") as string,
    };
  },
  getNetworkMapUrl: () => `${API_BASE}/network-map`,
  predict: async (payload: PredictionPayload): Promise<PredictionResult> => {
    const raw = await fetchJSON<Record<string, unknown>>("/predict", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    const data = (raw.data as Record<string, unknown> | undefined) || raw;
    const prob = Number(data.probability ?? data.Leak_Probability ?? 0);
    const risk = ((data.risk_level || data.Risk_Level || "LOW") as string).toUpperCase();
    const leakLabel = (data.status || data.prediction || "Normal") as string;

    return {
      ...data,
      prediction: leakLabel,
      leak: leakLabel.toLowerCase().includes("leak"),
      risk_level: risk,
      probability: prob,
      suggested_action: (data.alert_message || data.recommended_action || "") as string,
      maintenance_timing: risk === "HIGH" ? "Immediate" : risk === "MEDIUM" ? "Next maintenance window" : "Routine monitoring",
    };
  },
  getAlerts: async (): Promise<Alert[]> => {
    const raw = await fetchJSON<Record<string, unknown>>("/alerts").catch(() => ({}));
    return ((raw.alerts as Alert[] | undefined) || []).map((a) => ({
      ...a,
      severity: (a.severity || a.risk_level || "LOW") as string,
      message: (a.message || a.recommended_action || "") as string,
      timestamp: (a.timestamp || a.created_at || "") as string,
    }));
  },
  getHistory: async (pipeId?: string): Promise<Record<string, unknown>[]> => {
    const raw = await fetchJSON<Record<string, unknown>>(`/history${pipeId ? `?pipe_id=${pipeId}` : ""}`).catch(() => ({}));
    return (raw.history as Record<string, unknown>[] | undefined) || [];
  },
  getPredictions: async (): Promise<Record<string, unknown>[]> => {
    const raw = await fetchJSON<Record<string, unknown>>("/predictions").catch(() => ({}));
    return (raw.predictions as Record<string, unknown>[] | undefined) || [];
  },
};

// Helper to normalize field names (API might use camelCase or snake_case)
export function getPipeId(p: Record<string, unknown>): string {
  return (p.Pipe_ID || p.pipe_id || "Unknown") as string;
}

export function getRiskLevel(p: Record<string, unknown>): string {
  return ((p.Risk_Level || p.risk_level || "UNKNOWN") as string).toUpperCase();
}

export function getLeakProbability(p: Record<string, unknown>): number {
  return Number(p.Leak_Probability ?? p.leak_probability ?? p.Probability ?? p.probability ?? 0);
}
