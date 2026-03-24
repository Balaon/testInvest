import { useEffect, useRef } from "react";
import { createChart, type IChartApi, type CandlestickData } from "lightweight-charts";

type Props = {
  data: CandlestickData[];
};

export function CandleChart({ data }: Props) {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const chartRef = useRef<IChartApi | null>(null);

  useEffect(() => {
    if (!containerRef.current) return;
    const chart = createChart(containerRef.current, {
      autoSize: true,
      layout: { background: { color: "#020617" }, textColor: "#e2e8f0" },
      grid: { vertLines: { color: "#1e293b" }, horzLines: { color: "#1e293b" } }
    });
    const series = chart.addCandlestickSeries();
    series.setData(data);
    chartRef.current = chart;
    return () => chart.remove();
  }, [data]);

  return <div ref={containerRef} className="h-[72vh] w-full rounded-2xl border border-slate-800" />;
}
