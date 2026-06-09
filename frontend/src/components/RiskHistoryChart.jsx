import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from "recharts";

export default function RiskHistoryChart({ history }) {
  if (!history || history.length === 0) {
    return <p className="text-sm text-gray-400">No risk history available yet.</p>;
  }

  const data = history.map((h, i) => ({
    name: `#${i + 1}`,
    probability: Math.round(h.risk_probability * 100),
    label: h.risk_label,
    time: new Date(h.timestamp).toLocaleDateString(),
  }));

  return (
    <ResponsiveContainer width="100%" height={200}>
      <LineChart data={data} margin={{ left: 0, right: 10, top: 4, bottom: 4 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
        <XAxis dataKey="time" tick={{ fontSize: 10 }} />
        <YAxis domain={[0, 100]} tick={{ fontSize: 11 }} unit="%" />
        <Tooltip formatter={(v) => `${v}%`} />
        <Line
          type="monotone"
          dataKey="probability"
          stroke="#3b82f6"
          strokeWidth={2}
          dot={{ r: 4 }}
          activeDot={{ r: 6 }}
        />
      </LineChart>
    </ResponsiveContainer>
  );
}
