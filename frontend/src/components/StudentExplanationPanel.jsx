export default function StudentExplanationPanel({ explanation }) {
  if (!explanation?.top_factors?.length) return null;

  const { top_factors } = explanation;
  const positive = top_factors.filter((f) => f.shap_value > 0);
  const negative = top_factors.filter((f) => f.shap_value < 0);
  const maxAbs   = Math.max(...top_factors.map((f) => Math.abs(f.shap_value)), 0.001);

  return (
    <div className="space-y-4">
      {positive.length > 0 && (
        <div>
          <p className="mb-2 text-xs font-semibold uppercase tracking-wide text-red-600">
            Failure Factors ↑
          </p>
          <div className="space-y-2">
            {positive.map((f) => (
              <FactorRow key={f.feature} factor={f} maxAbs={maxAbs} color="red" />
            ))}
          </div>
        </div>
      )}

      {negative.length > 0 && (
        <div>
          <p className="mb-2 text-xs font-semibold uppercase tracking-wide text-green-600">
            Protective Factors ↓
          </p>
          <div className="space-y-2">
            {negative.map((f) => (
              <FactorRow key={f.feature} factor={f} maxAbs={maxAbs} color="green" />
            ))}
          </div>
        </div>
      )}

      {positive.length === 0 && negative.length === 0 && (
        <p className="text-sm text-gray-400">No significant factors found.</p>
      )}
    </div>
  );
}

function FactorRow({ factor, maxAbs, color }) {
  const pct      = Math.round((Math.abs(factor.shap_value) / maxAbs) * 100);
  const barColor = color === "red" ? "bg-red-400" : "bg-green-500";
  const valColor = color === "red" ? "text-red-700" : "text-green-700";

  return (
    <div>
      <div className="flex justify-between text-xs mb-0.5">
        <span className="font-medium text-gray-700">{factor.label}</span>
        <span className={`font-semibold ${valColor}`}>
          {factor.shap_value > 0 ? "+" : ""}{factor.shap_value.toFixed(3)}
        </span>
      </div>
      <div className="h-2 bg-gray-100 rounded-full overflow-hidden">
        <div className={`h-2 rounded-full ${barColor}`} style={{ width: `${pct}%` }} />
      </div>
      {factor.explanation && (
        <p className="mt-0.5 text-xs text-gray-400">{factor.explanation}</p>
      )}
    </div>
  );
}
