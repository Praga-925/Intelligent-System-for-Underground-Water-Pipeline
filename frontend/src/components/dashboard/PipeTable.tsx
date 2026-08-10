import { motion } from "framer-motion";
import { StatusBadge } from "./StatusBadge";
import { getPipeId, getRiskLevel, getLeakProbability, type PipeSnapshot } from "@/services/api";
import { ChevronRight } from "lucide-react";

interface PipeTableProps {
  pipes: PipeSnapshot[];
  selectedPipeId: string | null;
  onSelect: (pipeId: string) => void;
}

export function PipeTable({ pipes, selectedPipeId, onSelect }: PipeTableProps) {
  if (!pipes.length) {
    return (
      <div className="glass-panel p-8 text-center text-muted-foreground">
        No pipe data available.
      </div>
    );
  }

  return (
    <div className="glass-panel overflow-hidden">
      <div className="px-4 py-3 border-b border-border/50">
        <h2 className="text-sm font-display font-semibold text-foreground">
          Network Pipes
        </h2>
        <p className="text-xs text-muted-foreground mt-0.5">{pipes.length} pipes monitored</p>
      </div>
      <div className="divide-y divide-border/30 max-h-[400px] overflow-y-auto">
        {pipes.map((pipe, i) => {
          const id = getPipeId(pipe as Record<string, unknown>);
          const risk = getRiskLevel(pipe as Record<string, unknown>);
          const prob = getLeakProbability(pipe as Record<string, unknown>);
          const evalTime = (pipe.Evaluated_At || pipe.evaluated_at || "") as string;
          const isSelected = selectedPipeId === id;

          return (
            <motion.button
              key={id + i}
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ delay: i * 0.02 }}
              onClick={() => onSelect(id)}
              className={`w-full flex items-center justify-between px-4 py-3 text-left transition-colors hover:bg-secondary/50 focus:outline-none focus:bg-secondary/50 ${
                isSelected ? "bg-primary/5 border-l-2 border-l-primary" : ""
              }`}
            >
              <div className="flex items-center gap-3 min-w-0">
                <span className="font-display font-semibold text-sm text-foreground truncate">
                  {id}
                </span>
                <StatusBadge risk={risk} size="sm" />
              </div>
              <div className="flex items-center gap-3 shrink-0">
                <div className="text-right hidden sm:block">
                  <p className="text-xs text-muted-foreground">
                    {(prob * 100).toFixed(1)}% leak prob
                  </p>
                  {evalTime && (
                    <p className="text-[10px] text-muted-foreground/60">
                      {new Date(evalTime).toLocaleString()}
                    </p>
                  )}
                </div>
                <ChevronRight className="w-4 h-4 text-muted-foreground/40" />
              </div>
            </motion.button>
          );
        })}
      </div>
    </div>
  );
}

export function PipeTableSkeleton() {
  return (
    <div className="glass-panel overflow-hidden">
      <div className="px-4 py-3 border-b border-border/50">
        <div className="h-4 w-28 bg-muted rounded animate-pulse" />
      </div>
      {Array.from({ length: 5 }).map((_, i) => (
        <div key={i} className="flex items-center justify-between px-4 py-3 border-b border-border/20 animate-pulse">
          <div className="flex items-center gap-3">
            <div className="h-4 w-16 bg-muted rounded" />
            <div className="h-5 w-14 bg-muted rounded-full" />
          </div>
          <div className="h-3 w-20 bg-muted rounded" />
        </div>
      ))}
    </div>
  );
}
