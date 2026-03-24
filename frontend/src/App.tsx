import { Link, Route, Routes } from "react-router-dom";

import { AnalysisPage } from "@/pages/AnalysisPage";
import { DashboardPage } from "@/pages/DashboardPage";
import { TradingPage } from "@/pages/TradingPage";

export default function App() {
  return (
    <div className="min-h-screen bg-slate-950 text-slate-100">
      <header className="border-b border-slate-800">
        <nav className="mx-auto flex max-w-7xl gap-4 p-4 text-sm">
          <Link to="/">Кабинет</Link>
          <Link to="/trading">Trading</Link>
          <Link to="/analysis">Анализ</Link>
        </nav>
      </header>
      <main className="mx-auto max-w-7xl p-4">
        <Routes>
          <Route path="/" element={<DashboardPage />} />
          <Route path="/trading" element={<TradingPage />} />
          <Route path="/analysis" element={<AnalysisPage />} />
        </Routes>
      </main>
    </div>
  );
}
