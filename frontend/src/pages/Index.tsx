import { useState, useCallback, useEffect } from "react";
import { useQuery } from "@tanstack/react-query";
import { api, getRiskLevel, type PipeDetail as PipeDetailType, type PipeSnapshot } from "@/services/api";
import { Header } from "@/components/dashboard/Header";
import { KPICards, KPICardsSkeleton } from "@/components/dashboard/KPICards";
import { PipeTable, PipeTableSkeleton } from "@/components/dashboard/PipeTable";
import { PipeDetailPanel } from "@/components/dashboard/PipeDetail";
import { RiskDistributionChart, TrendChart } from "@/components/dashboard/RiskCharts";
import { NetworkMapButton } from "@/components/dashboard/NetworkMap";
import { PredictionPanel } from "@/components/dashboard/PredictionPanel";

export default function Index() {
  const [selectedPipeId, setSelectedPipeId] = useState<string | null>(null);
  const [lastRefresh, setLastRefresh] = useState<Date | null>(null);

  const {
    data: summary,
    isLoading: summaryLoading,
    refetch: refetchSummary,
    error: summaryError,
  } = useQuery({
    queryKey: ["risk-summary"],
    queryFn: api.getRiskSummary,
    refetchInterval: 30000,
  });

  const {
    data: pipeDetail,
    isLoading: detailLoading,
  } = useQuery({
    queryKey: ["pipe-detail", selectedPipeId],
    queryFn: () => api.getPipeDetails(selectedPipeId!),
    enabled: !!selectedPipeId,
  });

  const handleRefresh = useCallback(() => {
    refetchSummary();
    setLastRefresh(new Date());
  }, [refetchSummary]);

  useEffect(() => {
    if (summary) setLastRefresh(new Date());
  }, [summary]);

  // Derive KPIs
  const dist = summary?.risk_distribution || {};
  const pipes: PipeSnapshot[] = summary?.latest_snapshot || [];
  const trend = summary?.trend_summary || [];

  const highCount = dist["HIGH"] || dist["high"] || 0;
  const medCount = dist["MEDIUM"] || dist["medium"] || 0;
  const lowCount = dist["LOW"] || dist["low"] || 0;
  const totalRecords = summary?.total_records || pipes.length || 0;

  return (
    <div className="min-h-screen bg-background p-4 sm:p-6 lg:p-8">
      <div className="max-w-7xl mx-auto">
        <Header lastRefresh={lastRefresh} isLoading={summaryLoading} onRefresh={handleRefresh} />

        {summaryError && (
          <div className="glass-panel p-4 mb-6 border-destructive/30 text-sm text-destructive">
            Failed to connect to backend. Ensure API is running at http://127.0.0.1:8000
          </div>
        )}

        {summaryLoading ? <KPICardsSkeleton /> : (
          <KPICards total={totalRecords} high={highCount} medium={medCount} low={lowCount} />
        )}

        {/* Charts */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4 mb-6">
          {Object.keys(dist).length > 0 && <RiskDistributionChart distribution={dist} />}
          {trend.length > 0 && <TrendChart data={trend} />}
        </div>

        {/* Map button */}
        <div className="flex items-center gap-2 mb-4">
          <NetworkMapButton />
        </div>

        {/* Main content: Pipe list + Detail */}
        <div className="grid grid-cols-1 lg:grid-cols-5 gap-4">
          <div className="lg:col-span-2">
            {summaryLoading ? <PipeTableSkeleton /> : (
              <PipeTable
                pipes={pipes}
                selectedPipeId={selectedPipeId}
                onSelect={setSelectedPipeId}
              />
            )}
          </div>

          <div className="lg:col-span-3 space-y-4">
            <PipeDetailPanel
              detail={pipeDetail || null}
              isLoading={detailLoading}
              onClose={() => setSelectedPipeId(null)}
            />

            {selectedPipeId && pipeDetail && (
              <PredictionPanel pipeDetail={pipeDetail} />
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
