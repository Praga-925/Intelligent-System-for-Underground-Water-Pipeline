import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Zap, Loader2, CheckCircle, AlertTriangle } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { StatusBadge } from "./StatusBadge";
import { api, type PredictionPayload, type PredictionResult, type PipeDetail } from "@/services/api";

interface PredictionPanelProps {
  pipeDetail: PipeDetail | null;
}

export function PredictionPanel({ pipeDetail }: PredictionPanelProps) {
  const [isOpen, setIsOpen] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [result, setResult] = useState<PredictionResult | null>(null);
  const [error, setError] = useState<string | null>(null);

  const [form, setForm] = useState<Partial<PredictionPayload>>({});

  // Prefill from pipe detail
  const getDefaults = (): PredictionPayload => ({
    Pipe_ID: pipeDetail?.pipe_id || pipeDetail?.Pipe_ID || "",
    Location: (pipeDetail as Record<string, unknown>)?.location as string || (pipeDetail as Record<string, unknown>)?.Location as string || "Unknown",
    Pressure: pipeDetail?.pressure || 0,
    Flow: pipeDetail?.flow || 0,
    Demand: pipeDetail?.demand || 0,
    Hour_of_Day: new Date().getHours(),
    Pressure_Change: 0,
    Flow_Change: 0,
    Pressure_RollingMean: pipeDetail?.pressure_stats?.avg || pipeDetail?.pressure || 0,
    Pressure_RollingStd: 0,
    Flow_RollingMean: pipeDetail?.flow_stats?.avg || pipeDetail?.flow || 0,
    Pressure_Demand_Ratio: pipeDetail?.pressure && pipeDetail?.demand ? pipeDetail.pressure / pipeDetail.demand : 0,
    ...form,
  });

  const handlePredict = async () => {
    setIsLoading(true);
    setError(null);
    setResult(null);
    try {
      const payload = getDefaults();
      const res = await api.predict(payload);
      setResult(res);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Prediction failed");
    } finally {
      setIsLoading(false);
    }
  };

  if (!pipeDetail) return null;

  const pipeId = pipeDetail.pipe_id || pipeDetail.Pipe_ID || "Unknown";

  return (
    <div className="glass-panel overflow-hidden">
      <button
        onClick={() => { setIsOpen(!isOpen); setResult(null); setError(null); }}
        className="w-full flex items-center justify-between p-4 hover:bg-secondary/30 transition-colors"
      >
        <div className="flex items-center gap-2">
          <Zap className="w-4 h-4 text-primary" />
          <span className="text-sm font-display font-semibold text-foreground">Run Prediction</span>
        </div>
        <span className="text-xs text-muted-foreground">{pipeId}</span>
      </button>

      <AnimatePresence>
        {isOpen && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: "auto", opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            className="overflow-hidden"
          >
            <div className="p-4 border-t border-border/50 space-y-3">
              <div className="grid grid-cols-2 gap-2">
                {(["Pressure", "Flow", "Demand", "Hour_of_Day"] as const).map((field) => (
                  <div key={field}>
                    <label className="text-[10px] text-muted-foreground uppercase tracking-wider">{field.replace("_", " ")}</label>
                    <Input
                      type="number"
                      value={form[field] ?? getDefaults()[field]}
                      onChange={(e) => setForm({ ...form, [field]: parseFloat(e.target.value) || 0 })}
                      className="h-8 text-xs bg-secondary/40 border-border/50"
                    />
                  </div>
                ))}
              </div>

              <Button
                onClick={handlePredict}
                disabled={isLoading}
                size="sm"
                className="w-full bg-primary text-primary-foreground hover:bg-primary/90"
              >
                {isLoading ? (
                  <Loader2 className="w-3.5 h-3.5 mr-2 animate-spin" />
                ) : (
                  <Zap className="w-3.5 h-3.5 mr-2" />
                )}
                Predict Leak
              </Button>

              {error && (
                <div className="p-3 rounded-lg bg-destructive/10 border border-destructive/20 text-sm text-destructive">
                  {error}
                </div>
              )}

              <AnimatePresence>
                {result && (
                  <motion.div
                    initial={{ opacity: 0, y: 5 }}
                    animate={{ opacity: 1, y: 0 }}
                    className="p-4 rounded-lg bg-secondary/40 space-y-2"
                  >
                    <div className="flex items-center gap-2">
                      {(result.leak === true || result.prediction?.toLowerCase().includes("leak")) ? (
                        <AlertTriangle className="w-5 h-5 text-risk-high" />
                      ) : (
                        <CheckCircle className="w-5 h-5 text-risk-low" />
                      )}
                      <span className="font-display font-bold text-foreground">
                        {result.prediction || (result.leak ? "Leak Detected" : "Normal")}
                      </span>
                    </div>
                    <div className="flex items-center gap-2 flex-wrap">
                      {(result.risk_level || result.Risk_Level) && (
                        <StatusBadge risk={(result.risk_level || result.Risk_Level || "LOW")} size="sm" />
                      )}
                      {(result.probability ?? result.Leak_Probability) != null && (
                        <span className="text-xs text-muted-foreground">
                          {((result.probability ?? result.Leak_Probability ?? 0) * 100).toFixed(1)}% probability
                        </span>
                      )}
                    </div>
                    {(result.maintenance_timing || result.suggested_action) && (
                      <p className="text-xs text-muted-foreground mt-1">
                        {result.suggested_action || `Maintenance: ${result.maintenance_timing}`}
                      </p>
                    )}
                  </motion.div>
                )}
              </AnimatePresence>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
