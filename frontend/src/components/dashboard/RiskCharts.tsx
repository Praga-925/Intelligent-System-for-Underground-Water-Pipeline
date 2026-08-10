import { PieChart, Pie, Cell, ResponsiveContainer, AreaChart, Area, XAxis, YAxis, Tooltip, CartesianGrid } from "recharts";
import { getRiskColor } from "./StatusBadge";
import { motion } from "framer-motion";
import type { TrendEntry } from "@/services/api";

const tooltipStyle = {
  background: "hsl(0, 0%, 100%)",
  border: "1px solid hsl(var(--border))",
  borderRadius: "10px",
  fontSize: "12px",
  color: "hsl(var(--foreground))",
  boxShadow: "0 10px 24px -14px rgba(15, 23, 42, 0.35)",
};

interface RiskDistributionProps {
  distribution: Record<string, number>;
}

export function RiskDistributionChart({ distribution }: RiskDistributionProps) {
  const data = Object.entries(distribution).map(([name, value]) => ({ name, value }));
  if (!data.length) return null;

  return (
    <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="glass-panel p-4">
      <h3 className="text-sm font-display font-semibold text-foreground mb-3">Risk Distribution</h3>
      <div className="h-[180px]">
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie data={data} cx="50%" cy="50%" innerRadius={45} outerRadius={70} paddingAngle={3} dataKey="value">
              {data.map((entry) => (
                <Cell key={entry.name} fill={getRiskColor(entry.name)} stroke="transparent" />
              ))}
            </Pie>
            <Tooltip
              contentStyle={tooltipStyle}
              labelStyle={{ color: "hsl(var(--foreground))", fontWeight: 600 }}
              itemStyle={{ color: "hsl(var(--foreground))" }}
              formatter={(value: number, name: string) => [String(value), name.toUpperCase()]}
            />
          </PieChart>
        </ResponsiveContainer>
      </div>
      <div className="flex justify-center gap-4 mt-2">
        {data.map((entry) => (
          <div key={entry.name} className="flex items-center gap-1.5 text-xs text-muted-foreground">
            <span className="w-2 h-2 rounded-full" style={{ backgroundColor: getRiskColor(entry.name) }} />
            {entry.name} ({entry.value})
          </div>
        ))}
      </div>
    </motion.div>
  );
}

interface TrendChartProps {
  data: TrendEntry[];
  title?: string;
}

export function TrendChart({ data, title = "Leak Probability Trend" }: TrendChartProps) {
  if (!data.length) return null;

  const chartData = data.map((d) => ({
    time: d.date || d.timestamp || "",
    probability: (d.probability ?? d.Leak_Probability ?? 0) as number,
    pipe: d.pipe_id || d.Pipe_ID || "",
  }));

  return (
    <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="glass-panel p-4">
      <h3 className="text-sm font-display font-semibold text-foreground mb-3">{title}</h3>
      <div className="h-[200px]">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={chartData}>
            <defs>
              <linearGradient id="probGradient" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="hsl(187, 72%, 51%)" stopOpacity={0.3} />
                <stop offset="100%" stopColor="hsl(187, 72%, 51%)" stopOpacity={0} />
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
            <XAxis
              dataKey="time"
              tick={{ fontSize: 10, fill: "hsl(var(--muted-foreground))" }}
              tickLine={false}
              axisLine={false}
            />
            <YAxis
              tick={{ fontSize: 10, fill: "hsl(var(--muted-foreground))" }}
              tickLine={false}
              axisLine={false}
              domain={[0, 1]}
            />
            <Tooltip
              contentStyle={tooltipStyle}
              labelStyle={{ color: "hsl(var(--foreground))", fontWeight: 600 }}
              itemStyle={{ color: "hsl(var(--foreground))" }}
              formatter={(value: number) => [value.toFixed(2), "Probability"]}
            />
            <Area type="monotone" dataKey="probability" stroke="hsl(187, 72%, 51%)" fill="url(#probGradient)" strokeWidth={2} />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </motion.div>
  );
}
