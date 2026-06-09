import {
  BarChart,
  Bar,
  Cell,
  XAxis,
  YAxis,
  Tooltip,
  ReferenceLine,
  ResponsiveContainer,
} from "recharts";

const FEATURE_LABELS = {
  attendance_percentage: "Attendance %",
  quiz_average:          "Quiz Average",
  assignment_average:    "Assignment Avg",
  midterm_score:         "Midterm Score",
  participation_score:   "Participation",
  study_hours_per_week:  "Study Hrs/Week",
  previous_gpa:          "Previous GPA",
};

function CustomTooltip({ active, payload }) {
  if (!active || !payload?.length) return null;
  const { name, value } = payload[0].payload;
  const direction = value > 0 ? "↑ increases" : "↓ decreases";
  return (
    <div className="rounded border bg-white px-3 py-2 text-xs shadow">
      <p className="font-semibold">{FEATURE_LABELS[name] ?? name}</p>
      <p className={value > 0 ? "text-red-600" : "text-green-600"}>
        {direction} risk ({value.toFixed(4)})
      </p>
    </div>
  );
}

export default function SHAPChart({ features, values }) {
  const data = features
    .map((name, i) => ({ name, value: values[i] }))
    .sort((a, b) => Math.abs(b.value) - Math.abs(a.value));

  return (
    <div>
      <p className="mb-2 text-xs text-gray-500">
        <span className="inline-block mr-3">
          <span className="inline-block w-3 h-3 rounded-sm bg-red-400 mr-1 align-middle" />
          Increases risk
        </span>
        <span className="inline-block">
          <span className="inline-block w-3 h-3 rounded-sm bg-green-500 mr-1 align-middle" />
          Decreases risk
        </span>
      </p>

      <ResponsiveContainer width="100%" height={260}>
        <BarChart data={data} layout="vertical" margin={{ left: 10, right: 30, top: 4, bottom: 4 }}>
          <XAxis type="number" tick={{ fontSize: 11 }} />
          <YAxis
            type="category"
            dataKey="name"
            width={130}
            tick={{ fontSize: 11 }}
            tickFormatter={(v) => FEATURE_LABELS[v] ?? v}
          />
          <Tooltip content={<CustomTooltip />} />
          <ReferenceLine x={0} stroke="#9ca3af" strokeWidth={1.5} />
          <Bar dataKey="value" isAnimationActive={false} radius={[0, 3, 3, 0]}>
            {data.map((entry, i) => (
              <Cell
                key={i}
                fill={entry.value > 0 ? "#f87171" : "#4ade80"}
              />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
