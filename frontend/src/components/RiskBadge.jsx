const BADGE_STYLES = {
  "high":   "bg-red-100 text-red-700 border border-red-300",
  "medium": "bg-yellow-100 text-yellow-700 border border-yellow-300",
  "low":    "bg-green-100 text-green-700 border border-green-300",
};

const LABELS = {
  "high":   "High Failure Risk",
  "medium": "Medium Failure Risk",
  "low":    "Low Failure Risk",
};

export default function RiskBadge({ label, size = "sm" }) {
  const style = BADGE_STYLES[label] ?? "bg-gray-100 text-gray-600";
  const text  = LABELS[label] ?? label;
  const sz    = size === "lg" ? "px-3 py-1.5 text-sm font-semibold" : "px-2 py-0.5 text-xs font-medium";
  return (
    <span className={`rounded-full capitalize ${sz} ${style}`}>{text}</span>
  );
}
