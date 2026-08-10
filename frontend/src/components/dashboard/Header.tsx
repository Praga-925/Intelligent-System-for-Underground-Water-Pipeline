import { RefreshCw, Activity, Droplets } from "lucide-react";
import { Button } from "@/components/ui/button";
import { motion } from "framer-motion";

interface HeaderProps {
  lastRefresh: Date | null;
  isLoading: boolean;
  onRefresh: () => void;
}

export function Header({ lastRefresh, isLoading, onRefresh }: HeaderProps) {
  return (
    <motion.header
      initial={{ opacity: 0, y: -10 }}
      animate={{ opacity: 1, y: 0 }}
      className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 mb-8"
    >
      <div className="flex items-center gap-3">
        <div className="w-10 h-10 rounded-lg bg-primary/10 flex items-center justify-center glow-border-cyan">
          <Droplets className="w-5 h-5 text-primary" />
        </div>
        <div>
          <h1 className="text-xl sm:text-2xl font-display font-bold tracking-tight text-foreground">
            Pipeline Monitor
          </h1>
          <div className="flex items-center gap-2 text-xs text-muted-foreground mt-0.5">
            <Activity className="w-3 h-3 text-risk-low" />
            <span>System Online</span>
            {lastRefresh && (
              <>
                <span className="text-border">•</span>
                <span>Updated {lastRefresh.toLocaleTimeString()}</span>
              </>
            )}
          </div>
        </div>
      </div>

      <Button
        variant="outline"
        size="sm"
        onClick={onRefresh}
        disabled={isLoading}
        className="border-border hover:border-primary/50 hover:bg-primary/5 text-muted-foreground hover:text-primary transition-all"
      >
        <RefreshCw className={`w-3.5 h-3.5 mr-2 ${isLoading ? "animate-spin" : ""}`} />
        Refresh
      </Button>
    </motion.header>
  );
}
