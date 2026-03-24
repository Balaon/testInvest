import { useMemo, useState } from "react";
import { useMutation, useQuery } from "@tanstack/react-query";

import { api } from "@/api/client";
import { CandleChart } from "@/components/CandleChart";
import { RiskCalculator } from "@/components/RiskCalculator";
import { useHotkeys } from "@/hooks/useHotkeys";

export function TradingPage() {
  const [ticker, setTicker] = useState("SBER");
  const [side, setSide] = useState("buy");
  const [orderType, setOrderType] = useState("market");
  const [qty, setQty] = useState(1);

  const candles = useQuery({
    queryKey: ["candles", ticker],
    queryFn: async () => (await api.get(`/trading/candles/${ticker}`)).data
  });

  const orderBook = useQuery({
    queryKey: ["orderbook", ticker],
    queryFn: async () => (await api.get(`/trading/orderbook/${ticker}`)).data,
    refetchInterval: 2000
  });

  const submitOrder = useMutation({
    mutationFn: async () => (await api.post("/trading/orders", { ticker, side, order_type: orderType, quantity: qty })).data
  });

  useHotkeys({
    "ctrl+b": () => {
      setSide("buy");
      submitOrder.mutate();
    },
    "ctrl+s": () => {
      setSide("sell");
      submitOrder.mutate();
    }
  });

  const chartData = useMemo(
    () => (candles.data ?? []).map((c: any) => ({ time: c.time, open: c.open, high: c.high, low: c.low, close: c.close })),
    [candles.data]
  );

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-semibold">Trading</h1>
      <div className="flex flex-wrap items-center gap-2 rounded-2xl border border-slate-800 p-3">
        <input className="rounded bg-slate-900 p-2" value={ticker} onChange={(e) => setTicker(e.target.value.toUpperCase())} />
        <select className="rounded bg-slate-900 p-2" value={side} onChange={(e) => setSide(e.target.value)}>
          <option value="buy">buy</option>
          <option value="sell">sell</option>
        </select>
        <select className="rounded bg-slate-900 p-2" value={orderType} onChange={(e) => setOrderType(e.target.value)}>
          <option value="market">market</option>
          <option value="limit">limit</option>
          <option value="stop">stop</option>
          <option value="take-profit">take-profit</option>
          <option value="trailing">trailing</option>
          <option value="oco">oco</option>
        </select>
        <input className="rounded bg-slate-900 p-2" type="number" value={qty} onChange={(e) => setQty(Number(e.target.value))} />
        <button className="rounded bg-emerald-600 px-3 py-2" onClick={() => submitOrder.mutate()}>Send order</button>
      </div>

      <CandleChart data={chartData} />

      <div className="grid gap-4 md:grid-cols-2">
        <RiskCalculator />
        <div className="rounded-2xl border border-slate-800 p-4">
          <h3 className="mb-3 font-semibold">Order book</h3>
          <div className="grid grid-cols-2 gap-2 text-sm">
            <div>
              <p className="mb-1 text-slate-400">Bids</p>
              {(orderBook.data?.bids ?? []).slice(0, 6).map((b: any) => <div key={`b-${b.price}`}>{b.price} / {b.volume}</div>)}
            </div>
            <div>
              <p className="mb-1 text-slate-400">Asks</p>
              {(orderBook.data?.asks ?? []).slice(0, 6).map((a: any) => <div key={`a-${a.price}`}>{a.price} / {a.volume}</div>)}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
