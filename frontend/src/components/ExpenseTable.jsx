import CategoryBadge from "./CategoryBadge.jsx";

const CATEGORIES = ["", "Food", "Transport", "Entertainment", "Health", "Shopping", "Utilities", "Other"];

export default function ExpenseTable({ expenses, onDelete, onFilterChange, filter }) {
  if (expenses.length === 0) {
    return (
      <div className="text-center py-16 text-gray-400">
        <p className="text-4xl mb-3">🧾</p>
        <p className="text-sm">No expenses yet. Add one above.</p>
      </div>
    );
  }

  return (
    <div>
      {/* Filter bar */}
      <div className="flex items-center gap-3 mb-4">
        <label className="text-sm text-gray-500">Filter:</label>
        <select
          value={filter}
          onChange={(e) => onFilterChange(e.target.value)}
          className="border border-gray-300 rounded-lg px-3 py-1.5 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-400"
        >
          {CATEGORIES.map((c) => (
            <option key={c} value={c}>{c || "All categories"}</option>
          ))}
        </select>
        <span className="text-xs text-gray-400 ml-auto">{expenses.length} expense{expenses.length !== 1 ? "s" : ""}</span>
      </div>

      {/* Table */}
      <div className="overflow-x-auto rounded-xl border border-gray-200">
        <table className="w-full text-sm">
          <thead className="bg-gray-50 text-gray-500 uppercase text-xs tracking-wide">
            <tr>
              <th className="px-4 py-3 text-left">Date</th>
              <th className="px-4 py-3 text-left">Description</th>
              <th className="px-4 py-3 text-left">Category</th>
              <th className="px-4 py-3 text-right">Amount</th>
              <th className="px-4 py-3 text-right"></th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-100 bg-white">
            {expenses.map((e) => (
              <tr key={e.id} className="hover:bg-gray-50 transition-colors">
                <td className="px-4 py-3 text-gray-500 whitespace-nowrap">{e.date}</td>
                <td className="px-4 py-3 text-gray-800">{e.description}</td>
                <td className="px-4 py-3">
                  <CategoryBadge category={e.category} aiCategorized={e.ai_categorized} />
                </td>
                <td className="px-4 py-3 text-right font-medium text-gray-800 whitespace-nowrap">
                  ${e.amount.toFixed(2)}
                </td>
                <td className="px-4 py-3 text-right">
                  <button
                    onClick={() => onDelete(e.id)}
                    className="text-gray-300 hover:text-red-400 transition-colors text-lg leading-none"
                    title="Delete"
                  >
                    &times;
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
          <tfoot className="bg-gray-50 border-t border-gray-200">
            <tr>
              <td colSpan={3} className="px-4 py-3 text-xs text-gray-400">
                ✦ = AI categorized
              </td>
              <td className="px-4 py-3 text-right font-semibold text-gray-700">
                ${expenses.reduce((s, e) => s + e.amount, 0).toFixed(2)}
              </td>
              <td />
            </tr>
          </tfoot>
        </table>
      </div>
    </div>
  );
}
