import { cn } from "@/lib/utils";

interface StatusBadgeProps {
  risk: string;
  size?: "sm" | "md" | "lg";
  className?: string;
}

const riskConfig: Record<string, { bg: string; text: string; glow: string; dot: string }> = {
  HIGH: {
    bg: "bg-risk-high/15",
    text: "text-risk-high",
    glow: "risk-glow-high",
    dot: "bg-risk-high",
  },
  MEDIUM: {
    bg: "bg-risk-medium/15",
    text: "text-risk-medium",
    glow: "risk-glow-medium",
    dot: "bg-risk-medium",
  },
  LOW: {
    bg: "bg-risk-low/15",
    text: "text-risk-low",
    glow: "risk-glow-low",
    dot: "bg-risk-low",
  },
};

const sizeClasses = {
  sm: "text-xs px-2 py-0.5",
  md: "text-sm px-3 py-1",
  lg: "text-base px-4 py-1.5",
};

export function StatusBadge({ risk, size = "md", className }: StatusBadgeProps) {
  const config = riskConfig[risk.toUpperCase()] || riskConfig.LOW;

  return (
    <span
      className={cn(
        "inline-flex items-center gap-1.5 rounded-full font-display font-semibold tracking-wide uppercase",
        config.bg,
        config.text,
        config.glow,
        sizeClasses[size],
        className
      )}
    >
      <span className={cn("w-1.5 h-1.5 rounded-full animate-pulse-glow", config.dot)} />
      {risk.toUpperCase()}
    </span>
  );
}

export function getRiskColor(risk: string): string {
  switch (risk.toUpperCase()) {
    case "HIGH": return "hsl(0, 72%, 51%)";
    case "MEDIUM": return "hsl(32, 95%, 52%)";
    case "LOW": return "hsl(142, 71%, 45%)";
    default: return "hsl(215, 20%, 55%)";
  }
}
