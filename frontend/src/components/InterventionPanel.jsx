import { useState } from "react";
import { updateIntervention } from "../services/api";

const STATUS_STYLES = {
  open:        "bg-yellow-100 text-yellow-700",
  in_progress: "bg-blue-100 text-blue-700",
  completed:   "bg-green-100 text-green-700",
};

const STATUS_LABELS = {
  open:        "Open",
  in_progress: "In Progress",
  completed:   "Completed",
};

const PRIORITY_STYLES = {
  high:   "bg-red-100 text-red-700",
  medium: "bg-orange-100 text-orange-700",
  low:    "bg-blue-100 text-blue-700",
};

export default function InterventionPanel({ interventions: initial }) {
  const [interventions, setInterventions] = useState(initial || []);

  async function handleStatus(id, status) {
    const updated = await updateIntervention(id, status);
    setInterventions((prev) => prev.map((iv) => iv.id === updated.id ? updated : iv));
  }

  if (!interventions.length) {
    return <p className="text-sm text-gray-400">No interventions generated yet.</p>;
  }

  return (
    <ul className="space-y-3">
      {interventions.map((iv) => (
        <li key={iv.id} className="rounded-lg border bg-white p-4 shadow-sm">
          <div className="flex items-start justify-between gap-3 flex-wrap">
            <p className="text-sm font-medium text-gray-800 flex-1">{iv.text}</p>
            <div className="flex items-center gap-2 shrink-0">
              <span className={`rounded-full px-2 py-0.5 text-xs font-medium capitalize ${PRIORITY_STYLES[iv.priority] ?? ""}`}>
                {iv.priority}
              </span>
              <span className={`rounded-full px-2 py-0.5 text-xs font-medium ${STATUS_STYLES[iv.status] ?? ""}`}>
                {STATUS_LABELS[iv.status] ?? iv.status}
              </span>
            </div>
          </div>
          <div className="mt-3 flex gap-2">
            {["open", "in_progress", "completed"].map((s) => (
              <button
                key={s}
                onClick={() => handleStatus(iv.id, s)}
                disabled={iv.status === s}
                className={`rounded border px-2 py-0.5 text-xs transition
                  ${iv.status === s
                    ? "border-blue-500 bg-blue-500 text-white"
                    : "border-gray-300 text-gray-500 hover:bg-gray-50"}`}
              >
                {STATUS_LABELS[s]}
              </button>
            ))}
          </div>
        </li>
      ))}
    </ul>
  );
}
