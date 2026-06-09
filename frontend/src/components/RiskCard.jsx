const colorMap = {
  red: "bg-red-100 border-red-400 text-red-800",
  yellow: "bg-yellow-100 border-yellow-400 text-yellow-800",
  green: "bg-green-100 border-green-400 text-green-800",
};

export default function RiskCard({ label, count, color }) {
  return (
    <div
      className={`rounded-xl border-l-4 p-5 shadow-sm ${colorMap[color] ?? colorMap.green}`}
      role="status"
      aria-label={`${label}: ${count}`}
    >
      <p className="text-sm font-medium">{label}</p>
      <p className="mt-1 text-4xl font-bold">{count}</p>
    </div>
  );
}
