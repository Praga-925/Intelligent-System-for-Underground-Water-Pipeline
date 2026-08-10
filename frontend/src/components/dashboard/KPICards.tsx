import { Database, AlertTriangle, AlertCircle, ShieldCheck } from "lucide-react";
import { motion } from "framer-motion";

interface KPICardsProps {
  total: number;
  high: number;
  medium: number;
  low: number;
}

export function KPICards({ total, high, medium, low }: KPICardsProps) {
  const cards = [
    { label: "Total Records", value: total, icon: Database, color: "text-primary", bg: "bg-primary/10" },
    { label: "High Risk", value: high, icon: AlertTriangle, color: "text-risk-high", bg: "bg-risk-high/10" },
    { label: "Medium Risk", value: medium, icon: AlertCircle, color: "text-risk-medium", bg: "bg-risk-medium/10" },
    { label: "Low Risk", value: low, icon: ShieldCheck, color: "text-risk-low", bg: "bg-risk-low/10" },
  ];

  return (
    <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 sm:gap-4 mb-6">
      {cards.map((card, i) => (
        <motion.div
          key={card.label}
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: i * 0.05 }}
          className="glass-panel p-4 glow-border-cyan"
        >
          <div className="flex items-center justify-between mb-3">
            <span className="text-xs font-medium text-muted-foreground uppercase tracking-wider">
              {card.label}
            </span>
            <div className={`w-7 h-7 rounded-md ${card.bg} flex items-center justify-center`}>
              <card.icon className={`w-3.5 h-3.5 ${card.color}`} />
            </div>
          </div>
          <p className={`text-2xl sm:text-3xl font-display font-bold ${card.color}`}>
            {card.value}
          </p>
        </motion.div>
      ))}
    </div>
  );
}

export function KPICardsSkeleton() {
  return (
    <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 sm:gap-4 mb-6">
      {Array.from({ length: 4 }).map((_, i) => (
        <div key={i} className="glass-panel p-4 animate-pulse">
          <div className="h-3 w-20 bg-muted rounded mb-4" />
          <div className="h-8 w-16 bg-muted rounded" />
        </div>
      ))}
    </div>
  );
}
