const STYLES = {
  Food:          "bg-green-100 text-green-700",
  Transport:     "bg-blue-100 text-blue-700",
  Entertainment: "bg-purple-100 text-purple-700",
  Health:        "bg-red-100 text-red-700",
  Shopping:      "bg-yellow-100 text-yellow-700",
  Utilities:     "bg-gray-100 text-gray-600",
  Other:         "bg-slate-100 text-slate-500",
};

export default function CategoryBadge({ category, aiCategorized }) {
  const style = STYLES[category] ?? STYLES.Other;

  return (
    <span className={`inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-xs font-medium ${style}`}>
      {aiCategorized && (
        <span title="AI categorized" className="text-xs">✦</span>
      )}
      {category}
    </span>
  );
}
