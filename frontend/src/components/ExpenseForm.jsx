import { useState } from "react";
import { api } from "../api/client.js";

const CATEGORIES = ["Food", "Transport", "Entertainment", "Health", "Shopping", "Utilities", "Other"];

const today = () => new Date().toISOString().split("T")[0];

const emptyForm = { description: "", amount: "", date: today(), category: "" };

function validate(fields) {
  const errors = {};
  if (!fields.description.trim()) {
    errors.description = "Description is required.";
  } else if (fields.description.length > 200) {
    errors.description = "Description must be 200 characters or fewer.";
  }
  if (!fields.amount) {
    errors.amount = "Amount is required.";
  } else if (isNaN(fields.amount) || Number(fields.amount) <= 0) {
    errors.amount = "Amount must be a positive number.";
  }
  if (!fields.date) {
    errors.date = "Date is required.";
  } else if (fields.date > today()) {
    errors.date = "Date cannot be in the future.";
  }
  return errors;
}

export default function ExpenseForm({ onCreated, onError }) {
  const [fields, setFields] = useState(emptyForm);
  const [errors, setErrors] = useState({});
  const [submitting, setSubmitting] = useState(false);

  function handleChange(e) {
    setFields((f) => ({ ...f, [e.target.name]: e.target.value }));
    setErrors((e2) => ({ ...e2, [e.target.name]: undefined }));
  }

  async function handleSubmit(e) {
    e.preventDefault();
    const errs = validate(fields);
    if (Object.keys(errs).length > 0) {
      setErrors(errs);
      return;
    }
    setSubmitting(true);
    try {
      const body = {
        description: fields.description.trim(),
        amount: Number(fields.amount),
        date: fields.date,
      };
      if (fields.category) body.category = fields.category;
      const expense = await api.createExpense(body);
      onCreated(expense);
      setFields(emptyForm);
      setErrors({});
    } catch (err) {
      onError(err.message);
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <form onSubmit={handleSubmit} className="bg-white border border-gray-200 rounded-xl p-6 shadow-sm">
      <h2 className="text-lg font-semibold text-gray-800 mb-4">Add Expense</h2>

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        {/* Description */}
        <div className="sm:col-span-2">
          <label className="block text-sm font-medium text-gray-600 mb-1">Description</label>
          <input
            name="description"
            value={fields.description}
            onChange={handleChange}
            placeholder="e.g. Lunch at Café"
            className={`w-full border rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-400 ${
              errors.description ? "border-red-400" : "border-gray-300"
            }`}
          />
          {errors.description && <p className="text-xs text-red-500 mt-1">{errors.description}</p>}
        </div>

        {/* Amount */}
        <div>
          <label className="block text-sm font-medium text-gray-600 mb-1">Amount ($)</label>
          <input
            name="amount"
            type="number"
            min="0.01"
            step="0.01"
            value={fields.amount}
            onChange={handleChange}
            placeholder="0.00"
            className={`w-full border rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-400 ${
              errors.amount ? "border-red-400" : "border-gray-300"
            }`}
          />
          {errors.amount && <p className="text-xs text-red-500 mt-1">{errors.amount}</p>}
        </div>

        {/* Date */}
        <div>
          <label className="block text-sm font-medium text-gray-600 mb-1">Date</label>
          <input
            name="date"
            type="date"
            max={today()}
            value={fields.date}
            onChange={handleChange}
            className={`w-full border rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-400 ${
              errors.date ? "border-red-400" : "border-gray-300"
            }`}
          />
          {errors.date && <p className="text-xs text-red-500 mt-1">{errors.date}</p>}
        </div>

        {/* Category */}
        <div className="sm:col-span-2">
          <label className="block text-sm font-medium text-gray-600 mb-1">
            Category <span className="text-gray-400 font-normal">(optional — AI will assign if left blank)</span>
          </label>
          <select
            name="category"
            value={fields.category}
            onChange={handleChange}
            className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-400"
          >
            <option value="">Let AI decide</option>
            {CATEGORIES.map((c) => (
              <option key={c} value={c}>{c}</option>
            ))}
          </select>
        </div>
      </div>

      <button
        type="submit"
        disabled={submitting}
        className="mt-4 w-full bg-indigo-600 hover:bg-indigo-700 disabled:bg-indigo-300 text-white font-medium py-2 px-4 rounded-lg text-sm transition-colors"
      >
        {submitting ? "Saving…" : "Add Expense"}
      </button>
    </form>
  );
}
