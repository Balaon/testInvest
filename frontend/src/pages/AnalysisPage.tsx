import { useEffect, useState } from "react";
import { useQuery } from "@tanstack/react-query";

import { api } from "@/api/client";

export function AnalysisPage() {
  const [ticker, setTicker] = useState("SBER");
  const [buyVolume, setBuyVolume] = useState(1200);
  const [sellVolume, setSellVolume] = useState(900);
  const [timer, setTimer] = useState(5);

  const prediction = useQuery({
    queryKey: ["prediction", ticker, buyVolume, sellVolume],
    queryFn: async () => (await api.get("/analysis/predict", { params: { ticker, buy_volume: buyVolume, sell_volume: sellVolume } })).data
  });

  useEffect(() => {
    const id = setInterval(() => {
      prediction.refetch();
      setTimer(5);
    }, 5000);
    const tick = setInterval(() => setTimer((s) => (s <= 1 ? 5 : s - 1)), 1000);
    return () => {
      clearInterval(id);
      clearInterval(tick);
    };
  }, [prediction]);

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-semibold">Анализ и ML</h1>
      <div className="flex flex-wrap gap-2 rounded-2xl border border-slate-800 p-3">
        <input className="rounded bg-slate-900 p-2" value={ticker} onChange={(e) => setTicker(e.target.value.toUpperCase())} />
        <input className="rounded bg-slate-900 p-2" type="number" value={buyVolume} onChange={(e) => setBuyVolume(Number(e.target.value))} />
        <input className="rounded bg-slate-900 p-2" type="number" value={sellVolume} onChange={(e) => setSellVolume(Number(e.target.value))} />
      </div>
      <div className="rounded-2xl border border-slate-800 p-4">
        <p className="text-slate-400">Обновление через: {timer} сек</p>
        <p className="mt-2 text-lg">
          Направление: <span className="font-semibold">{prediction.data?.direction ?? "-"}</span>
        </p>
        <p className="text-lg">
          Вероятность: <span className="font-semibold">{prediction.data ? `${(prediction.data.probability * 100).toFixed(2)}%` : "-"}</span>
        </p>
      </div>
    </div>
  );
}
