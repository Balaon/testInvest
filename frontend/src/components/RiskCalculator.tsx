import { useMemo, useState } from "react";

export function RiskCalculator() {
  const [deposit, setDeposit] = useState(300000);
  const [riskPercent, setRiskPercent] = useState(1);
  const [entry, setEntry] = useState(100);
  const [stop, setStop] = useState(98);

  const result = useMemo(() => {
    const riskMoney = (deposit * riskPercent) / 100;
    const perShareRisk = Math.max(0.0001, Math.abs(entry - stop));
    const qty = Math.floor(riskMoney / perShareRisk);
    return { riskMoney, qty };
  }, [deposit, riskPercent, entry, stop]);

  return (
    <div className="rounded-2xl border border-slate-800 p-4">
      <h3 className="mb-3 font-semibold">Risk calculator</h3>
      <div className="grid grid-cols-2 gap-2 text-sm">
        <input className="rounded bg-slate-900 p-2" type="number" value={deposit} onChange={(e) => setDeposit(Number(e.target.value))} />
        <input className="rounded bg-slate-900 p-2" type="number" value={riskPercent} onChange={(e) => setRiskPercent(Number(e.target.value))} />
        <input className="rounded bg-slate-900 p-2" type="number" value={entry} onChange={(e) => setEntry(Number(e.target.value))} />
        <input className="rounded bg-slate-900 p-2" type="number" value={stop} onChange={(e) => setStop(Number(e.target.value))} />
      </div>
      <p className="mt-3 text-sm text-slate-300">Риск: {result.riskMoney.toFixed(2)} RUB, объём: {result.qty} шт.</p>
    </div>
  );
}
