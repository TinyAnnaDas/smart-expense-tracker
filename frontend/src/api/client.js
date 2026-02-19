const BASE_URL = "http://localhost:5000/api";

async function request(path, options = {}) {
  const res = await fetch(`${BASE_URL}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });

  const data = await res.json();

  if (!res.ok) {
    const err = new Error(data.error || "Request failed");
    err.field = data.field || null;
    err.status = res.status;
    throw err;
  }

  return data;
}

export const api = {
  getExpenses: (params = {}) => {
    const query = new URLSearchParams(
      Object.fromEntries(Object.entries(params).filter(([, v]) => v != null))
    ).toString();
    return request(`/expenses${query ? `?${query}` : ""}`);
  },

  getExpense: (id) => request(`/expenses/${id}`),

  createExpense: (body) =>
    request("/expenses", { method: "POST", body: JSON.stringify(body) }),

  deleteExpense: (id) => request(`/expenses/${id}`, { method: "DELETE" }),

  getSummary: () => request("/expenses/summary"),
};
