import { useQuery } from "@tanstack/react-query";

import { api } from "@/api/client";

export function DashboardPage() {
  const balance = useQuery({
    queryKey: ["balance"],
    queryFn: async () => (await api.get("/cabinet/balance")).data
  });

  const watchlist = useQuery({
    queryKey: ["watchlist"],
    queryFn: async () => (await api.get("/cabinet/watchlist")).data
  });

  const history = useQuery({
    queryKey: ["history"],
    queryFn: async () => (await api.get("/cabinet/history")).data
  });

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-semibold">Личный кабинет</h1>
      <div className="grid gap-4 md:grid-cols-3">
        <div className="rounded-2xl border border-slate-800 p-4">Balance: {balance.data?.balance?.toFixed?.(2) ?? "-"}</div>
        <div className="rounded-2xl border border-slate-800 p-4">Equity: {balance.data?.equity?.toFixed?.(2) ?? "-"}</div>
        <div className="rounded-2xl border border-slate-800 p-4">PnL: {balance.data?.pnl?.toFixed?.(2) ?? "-"}</div>
      </div>
      <div className="grid gap-4 md:grid-cols-2">
        <div className="rounded-2xl border border-slate-800 p-4">
          <h2 className="mb-2 font-semibold">Watchlist</h2>
          <ul className="space-y-1 text-sm text-slate-300">
            {(watchlist.data ?? []).map((w: any) => (
              <li key={w.id}>{w.ticker} - {w.name}</li>
            ))}
          </ul>
        </div>
        <div className="rounded-2xl border border-slate-800 p-4">
          <h2 className="mb-2 font-semibold">История ордеров</h2>
          <ul className="space-y-1 text-sm text-slate-300">
            {(history.data ?? []).slice(0, 8).map((o: any) => (
              <li key={o.id}>{o.ticker} {o.side} {o.order_type} ({o.status})</li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  );
}
