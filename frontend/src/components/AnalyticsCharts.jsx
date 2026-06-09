import { PieChart, Pie, Cell, Tooltip, Legend, ResponsiveContainer } from "recharts";

const RISK_COLORS = { high: "#ef4444", medium: "#f59e0b", low: "#22c55e" };
const RISK_LABELS = { high: "High Risk", medium: "Medium Risk", low: "Low Risk" };

export default function AnalyticsCharts({ students }) {
  if (!students.length) return null;

  const counts = { high: 0, medium: 0, low: 0 };
  students.forEach((s) => { if (s.risk_label) counts[s.risk_label]++; });
  const total = students.length;

  const data = ["high", "medium", "low"]
    .filter((k) => counts[k] > 0)
    .map((k) => ({
      name: RISK_LABELS[k],
      value: counts[k],
      pct: Math.round((counts[k] / total) * 100),
      key: k,
    }));

  const renderLabel = ({ cx, cy, midAngle, innerRadius, outerRadius, pct }) => {
    if (pct < 5) return null;
    const RADIAN = Math.PI / 180;
    const r = innerRadius + (outerRadius - innerRadius) * 0.5;
    const x = cx + r * Math.cos(-midAngle * RADIAN);
    const y = cy + r * Math.sin(-midAngle * RADIAN);
    return (
      <text x={x} y={y} fill="white" textAnchor="middle" dominantBaseline="central"
        fontSize={13} fontWeight="bold">
        {pct}%
      </text>
    );
  };

  return (
    <div className="rounded-lg border bg-white p-5">
      <h3 className="mb-1 text-sm font-semibold text-gray-700">Risk Distribution</h3>
      <p className="mb-3 text-xs text-gray-400">Number of students per risk category</p>
      <ResponsiveContainer width="100%" height={220}>
        <PieChart>
          <Pie
            data={data}
            dataKey="value"
            nameKey="name"
            cx="50%"
            cy="50%"
            outerRadius={85}
            labelLine={false}
            label={renderLabel}
          >
            {data.map((entry) => <Cell key={entry.key} fill={RISK_COLORS[entry.key]} />)}
          </Pie>
          <Tooltip formatter={(v, name) => [`${v} students`, name]} />
          <Legend formatter={(v) => <span className="text-xs">{v}</span>} />
        </PieChart>
      </ResponsiveContainer>
    </div>
  );
}
