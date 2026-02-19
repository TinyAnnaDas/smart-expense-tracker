import { useState, useEffect, useCallback } from "react";
import { api } from "./api/client.js";
import ExpenseForm from "./components/ExpenseForm.jsx";
import ExpenseTable from "./components/ExpenseTable.jsx";
import SummaryView from "./components/SummaryView.jsx";
import ErrorBanner from "./components/ErrorBanner.jsx";

const TABS = ["expenses", "summary"];

export default function App() {
  const [tab, setTab] = useState("expenses");
  const [expenses, setExpenses] = useState([]);
  const [summary, setSummary] = useState({});
  const [filter, setFilter] = useState("");
  const [loading, setLoading] = useState(true);
  const [summaryLoading, setSummaryLoading] = useState(false);
  const [error, setError] = useState(null);

  const fetchExpenses = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const params = filter ? { category: filter } : {};
      const data = await api.getExpenses(params);
      setExpenses(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, [filter]);

  const fetchSummary = useCallback(async () => {
    setSummaryLoading(true);
    try {
      const data = await api.getSummary();
      setSummary(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setSummaryLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchExpenses();
  }, [fetchExpenses]);

  useEffect(() => {
    if (tab === "summary") fetchSummary();
  }, [tab, fetchSummary]);

  function handleCreated(expense) {
    setExpenses((prev) => [expense, ...prev]);
  }

  async function handleDelete(id) {
    try {
      await api.deleteExpense(id);
      setExpenses((prev) => prev.filter((e) => e.id !== id));
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b border-gray-200 px-6 py-4">
        <div className="max-w-3xl mx-auto flex items-center justify-between">
          <div>
            <h1 className="text-xl font-bold text-gray-900">Expense Tracker</h1>
            <p className="text-xs text-gray-400 mt-0.5">AI-powered categorization</p>
          </div>
          {/* Tabs */}
          <nav className="flex gap-1 bg-gray-100 p-1 rounded-lg">
            {TABS.map((t) => (
              <button
                key={t}
                onClick={() => setTab(t)}
                className={`px-4 py-1.5 rounded-md text-sm font-medium capitalize transition-colors ${
                  tab === t
                    ? "bg-white text-gray-800 shadow-sm"
                    : "text-gray-500 hover:text-gray-700"
                }`}
              >
                {t}
              </button>
            ))}
          </nav>
        </div>
      </header>

      {/* Main */}
      <main className="max-w-3xl mx-auto px-6 py-8 space-y-6">
        <ErrorBanner message={error} onDismiss={() => setError(null)} />

        {tab === "expenses" && (
          <>
            <ExpenseForm onCreated={handleCreated} onError={setError} />

            {loading ? (
              <p className="text-center text-gray-400 py-12">Loading expenses…</p>
            ) : (
              <ExpenseTable
                expenses={expenses}
                onDelete={handleDelete}
                onFilterChange={setFilter}
                filter={filter}
              />
            )}
          </>
        )}

        {tab === "summary" && (
          <SummaryView summary={summary} loading={summaryLoading} />
        )}
      </main>
    </div>
  );
}
