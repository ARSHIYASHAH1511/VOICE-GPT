import { useState, useEffect } from "react";

export default function MetricsCard() {
  const [metrics, setMetrics] = useState(null);

  useEffect(() => {
    const fetchMetrics = async () => {
      try {
        const response = await fetch("http://localhost:3002/api/v1/telemetry/metrics", {
          headers: { "X-API-Key": "development_api_key_123" }
        });
        if (response.ok) {
          const data = await response.json();
          setMetrics(data.data);
        }
      } catch (err) {
        console.error("Failed to fetch metrics", err);
      }
    };
    
    fetchMetrics();
    const interval = setInterval(fetchMetrics, 5000);
    return () => clearInterval(interval);
  }, []);

  if (!metrics) return null;

  return (
    <div className="bg-zinc-800/50 border border-zinc-700/50 rounded-2xl p-5 mb-6 shadow-inner">
      <h3 className="text-sm font-semibold text-zinc-400 mb-4 uppercase tracking-wider">System Metrics</h3>
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div>
          <div className="text-xs text-zinc-500">Active Persona</div>
          <div className="text-lg font-bold text-white truncate">{metrics.active_persona}</div>
        </div>
        <div>
          <div className="text-xs text-zinc-500">Total Requests</div>
          <div className="text-lg font-bold text-white">{metrics.total_requests}</div>
        </div>
        <div>
          <div className="text-xs text-zinc-500">Avg Quality</div>
          <div className="text-lg font-bold text-green-400">{metrics.average_score?.toFixed(1) || 0}%</div>
        </div>
        <div>
          <div className="text-xs text-zinc-500">Uptime</div>
          <div className="text-lg font-bold text-indigo-400">
            {Math.floor(metrics.uptime_seconds / 60)}m {Math.floor(metrics.uptime_seconds % 60)}s
          </div>
        </div>
      </div>
    </div>
  );
}
