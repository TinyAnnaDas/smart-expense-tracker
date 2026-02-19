import CategoryBadge from "./CategoryBadge.jsx";

export default function SummaryView({ summary, loading }) {
  if (loading) {
    return <p className="text-center text-gray-400 py-12">Loading summary…</p>;
  }

  const entries = Object.entries(summary).sort((a, b) => b[1] - a[1]);
  const total = entries.reduce((s, [, v]) => s + v, 0);

  if (entries.length === 0) {
    return (
      <div className="text-center py-16 text-gray-400">
        <p className="text-4xl mb-3">📊</p>
        <p className="text-sm">No data yet. Add some expenses first.</p>
      </div>
    );
  }

  return (
    <div className="bg-white border border-gray-200 rounded-xl shadow-sm overflow-hidden">
      <div className="px-6 py-4 border-b border-gray-100 flex items-center justify-between">
        <h2 className="text-lg font-semibold text-gray-800">Spending by Category</h2>
        <span className="text-sm text-gray-500">Total: <strong className="text-gray-800">${total.toFixed(2)}</strong></span>
      </div>

      <ul className="divide-y divide-gray-100">
        {entries.map(([category, amount]) => {
          const pct = total > 0 ? (amount / total) * 100 : 0;
          return (
            <li key={category} className="px-6 py-4">
              <div className="flex items-center justify-between mb-2">
                <CategoryBadge category={category} aiCategorized={false} />
                <span className="text-sm font-medium text-gray-700">${amount.toFixed(2)}</span>
              </div>
              <div className="w-full bg-gray-100 rounded-full h-1.5">
                <div
                  className="bg-indigo-500 h-1.5 rounded-full transition-all duration-500"
                  style={{ width: `${pct}%` }}
                />
              </div>
              <p className="text-xs text-gray-400 mt-1 text-right">{pct.toFixed(1)}%</p>
            </li>
          );
        })}
      </ul>
    </div>
  );
}
