import { motion, AnimatePresence } from "framer-motion";
import { StatusBadge } from "./StatusBadge";
import { type PipeDetail as PipeDetailType, getRiskLevel, getLeakProbability } from "@/services/api";
import {
  Gauge, Droplets, Thermometer, Activity, Clock, ShieldAlert,
  Wrench, TrendingUp, X
} from "lucide-react";

interface PipeDetailPanelProps {
  detail: PipeDetailType | null;
  isLoading: boolean;
  onClose: () => void;
}

function StatCard({ icon: Icon, label, value, unit, className }: {
  icon: React.ElementType; label: string; value: string | number | null | undefined; unit?: string; className?: string;
}) {
  const display = value != null && value !== "" ? `${value}${unit || ""}` : "N/A";
  return (
    <div className={`flex items-center gap-2.5 p-3 rounded-lg bg-secondary/40 ${className || ""}`}>
      <Icon className="w-4 h-4 text-primary shrink-0" />
      <div className="min-w-0">
        <p className="text-[10px] text-muted-foreground uppercase tracking-wider">{label}</p>
        <p className="text-sm font-display font-semibold text-foreground truncate">{display}</p>
      </div>
    </div>
  );
}

function StatsBlock({ title, stats }: {
  title: string;
  stats: { avg?: number; min?: number; max?: number; max_timestamp?: string } | undefined;
}) {
  if (!stats) return null;
  return (
    <div className="space-y-2">
      <h4 className="text-xs font-display font-semibold text-muted-foreground uppercase tracking-wider">{title}</h4>
      <div className="grid grid-cols-3 gap-2 text-center">
        {(["avg", "min", "max"] as const).map((k) => (
          <div key={k} className="p-2 rounded-md bg-secondary/30">
            <p className="text-[10px] text-muted-foreground uppercase">{k}</p>
            <p className="text-sm font-display font-semibold text-foreground">
              {stats[k] != null ? Number(stats[k]).toFixed(2) : "N/A"}
            </p>
          </div>
        ))}
      </div>
      {stats.max_timestamp && (
        <p className="text-[10px] text-muted-foreground flex items-center gap-1">
          <Clock className="w-2.5 h-2.5" /> Peak: {new Date(stats.max_timestamp).toLocaleString()}
        </p>
      )}
    </div>
  );
}

export function PipeDetailPanel({ detail, isLoading, onClose }: PipeDetailPanelProps) {
  return (
    <AnimatePresence mode="wait">
      {isLoading && (
        <motion.div
          key="loading"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          className="glass-panel p-6 space-y-4"
        >
          {Array.from({ length: 6 }).map((_, i) => (
            <div key={i} className="h-4 bg-muted rounded animate-pulse" style={{ width: `${70 + Math.random() * 30}%` }} />
          ))}
        </motion.div>
      )}

      {!isLoading && !detail && (
        <motion.div
          key="empty"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          className="glass-panel p-8 text-center"
        >
          <Activity className="w-8 h-8 text-muted-foreground/40 mx-auto mb-3" />
          <p className="text-sm text-muted-foreground">Select a pipe to view details</p>
        </motion.div>
      )}

      {!isLoading && detail && (
        <motion.div
          key="detail"
          initial={{ opacity: 0, x: 10 }}
          animate={{ opacity: 1, x: 0 }}
          exit={{ opacity: 0, x: -10 }}
          className="glass-panel overflow-hidden"
        >
          {/* Header */}
          <div className="flex items-center justify-between p-4 border-b border-border/50">
            <div>
              <h2 className="font-display font-bold text-lg text-foreground">
                {detail.pipe_id || detail.Pipe_ID || "Unknown Pipe"}
              </h2>
              <p className="text-xs text-muted-foreground mt-0.5">Pipe Intelligence</p>
            </div>
            <div className="flex items-center gap-2">
              <StatusBadge risk={getRiskLevel(detail as Record<string, unknown>)} size="md" />
              <button onClick={onClose} className="p-1.5 rounded-md hover:bg-secondary/60 text-muted-foreground transition-colors">
                <X className="w-4 h-4" />
              </button>
            </div>
          </div>

          <div className="p-4 space-y-5 max-h-[60vh] overflow-y-auto">
            {/* Probability */}
            <div>
              <p className="text-xs text-muted-foreground mb-1">Leak Probability</p>
              <div className="flex items-center gap-3">
                <div className="flex-1 h-2 rounded-full bg-secondary/60 overflow-hidden">
                  <motion.div
                    initial={{ width: 0 }}
                    animate={{ width: `${getLeakProbability(detail as Record<string, unknown>) * 100}%` }}
                    transition={{ duration: 0.6, ease: "easeOut" }}
                    className={`h-full rounded-full ${
                      getRiskLevel(detail as Record<string, unknown>) === "HIGH"
                        ? "bg-risk-high"
                        : getRiskLevel(detail as Record<string, unknown>) === "MEDIUM"
                        ? "bg-risk-medium"
                        : "bg-risk-low"
                    }`}
                  />
                </div>
                <span className="text-sm font-display font-bold text-foreground">
                  {(getLeakProbability(detail as Record<string, unknown>) * 100).toFixed(1)}%
                </span>
              </div>
            </div>

            {/* Health & Burst */}
            <div className="grid grid-cols-2 gap-3">
              <div className="p-3 rounded-lg bg-secondary/40">
                <p className="text-[10px] text-muted-foreground uppercase tracking-wider">Health</p>
                <p className="text-sm font-display font-semibold text-foreground">
                  {detail.health_state || detail.health_score || "N/A"}
                </p>
              </div>
              <div className={`p-3 rounded-lg ${detail.burst_risk && detail.burst_risk !== "Low" ? "bg-risk-high/10" : "bg-secondary/40"}`}>
                <p className="text-[10px] text-muted-foreground uppercase tracking-wider flex items-center gap-1">
                  <ShieldAlert className="w-2.5 h-2.5" /> Burst Risk
                </p>
                <p className="text-sm font-display font-semibold text-foreground">
                  {detail.burst_risk != null ? String(detail.burst_risk) : "N/A"}
                </p>
                {detail.burst_risk_reason && (
                  <p className="text-[10px] text-muted-foreground mt-0.5">{detail.burst_risk_reason}</p>
                )}
              </div>
            </div>

            {/* Sensor Readings */}
            <div>
              <h4 className="text-xs font-display font-semibold text-muted-foreground uppercase tracking-wider mb-2">
                Sensor Readings
              </h4>
              <div className="grid grid-cols-2 gap-2">
                <StatCard icon={Gauge} label="Pressure" value={detail.pressure?.toFixed(2)} unit=" psi" />
                <StatCard icon={Droplets} label="Flow" value={detail.flow?.toFixed(2)} unit=" L/s" />
                <StatCard icon={TrendingUp} label="Demand" value={detail.demand?.toFixed(2)} />
                <StatCard
                  icon={Thermometer}
                  label="Temperature"
                  value={detail.temperature != null ? detail.temperature.toFixed(1) : null}
                  unit="°C"
                />
              </div>
              {detail.temperature == null && (
                <p className="text-[10px] text-muted-foreground/60 mt-1 italic">
                  Temperature sensor not available in current dataset
                </p>
              )}
            </div>

            {/* Pressure & Flow Stats */}
            <StatsBlock title="Pressure Statistics" stats={detail.pressure_stats} />
            <StatsBlock title="Flow Statistics" stats={detail.flow_stats} />

            {/* Timestamps */}
            {(detail.high_pressure_time || detail.latest_evaluation_time) && (
              <div className="space-y-1">
                {detail.high_pressure_time && (
                  <p className="text-[10px] text-muted-foreground flex items-center gap-1">
                    <Clock className="w-2.5 h-2.5" /> High Pressure: {new Date(detail.high_pressure_time).toLocaleString()}
                  </p>
                )}
                {detail.latest_evaluation_time && (
                  <p className="text-[10px] text-muted-foreground flex items-center gap-1">
                    <Clock className="w-2.5 h-2.5" /> Last Eval: {new Date(detail.latest_evaluation_time).toLocaleString()}
                  </p>
                )}
              </div>
            )}

            {/* Recommended Action */}
            {detail.recommended_action && (
              <div className="p-3 rounded-lg bg-primary/5 border border-primary/20">
                <div className="flex items-center gap-2 mb-1">
                  <Wrench className="w-3.5 h-3.5 text-primary" />
                  <span className="text-xs font-display font-semibold text-primary uppercase">Recommended Action</span>
                  {detail.urgency && (
                    <StatusBadge risk={detail.urgency.toUpperCase() === "HIGH" ? "HIGH" : detail.urgency.toUpperCase() === "MEDIUM" ? "MEDIUM" : "LOW"} size="sm" />
                  )}
                </div>
                <p className="text-sm text-foreground">{detail.recommended_action}</p>
              </div>
            )}
          </div>
        </motion.div>
      )}
    </AnimatePresence>
  );
}
