import { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import Navbar from "../components/Navbar";
import SHAPChart from "../components/SHAPChart";
import InterventionPanel from "../components/InterventionPanel";
import RiskBadge from "../components/RiskBadge";
import StudentExplanationPanel from "../components/StudentExplanationPanel";
import RiskHistoryChart from "../components/RiskHistoryChart";
import {
  getStudent, getPrediction, getExplanation,
  getInterventions, getRiskHistory, deleteStudent,
} from "../services/api";

export default function StudentDetails() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [student, setStudent]             = useState(null);
  const [prediction, setPrediction]       = useState(null);
  const [explanation, setExplanation]     = useState(null);
  const [interventions, setInterventions] = useState([]);
  const [history, setHistory]             = useState([]);
  const [loading, setLoading]             = useState(true);
  const [error, setError]                 = useState(null);
  const [confirmDelete, setConfirmDelete] = useState(false);
  const [deleting, setDeleting]           = useState(false);

  useEffect(() => {
    Promise.all([
      getStudent(id),
      getPrediction(id),
      getExplanation(id),
      getInterventions(id),
      getRiskHistory(id),
    ])
      .then(([s, p, ex, iv, hist]) => {
        setStudent(s);
        setPrediction(p);
        setExplanation(ex);
        setInterventions(Array.isArray(iv) ? iv : []);
        setHistory(Array.isArray(hist) ? hist : []);
      })
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, [id]);

  async function handleDelete() {
    setDeleting(true);
    try { await deleteStudent(id); navigate("/students"); }
    catch (e) { setError(e.message); setDeleting(false); setConfirmDelete(false); }
  }

  if (loading) return <><Navbar /><LoadingSkeleton /></>;
  if (error)   return <><Navbar /><div className="mx-auto max-w-4xl p-6"><div className="rounded-xl border border-red-200 bg-red-50 p-4 text-red-700">{error}</div></div></>;
  if (!student) return <><Navbar /><p className="p-6 text-gray-500">Student not found.</p></>;

  // failure_prob = P(high risk) from probabilities dict — always consistent with label
  const probas = prediction?.probabilities;
  const failurePct = probas?.high != null
    ? Math.round(probas.high * 100)
    : prediction?.risk_score != null
      ? Math.round(prediction.risk_score * 100)
      : null;

  const riskLabel = prediction?.risk_label ?? student.risk_label;

  return (
    <>
      <Navbar />
      <main className="mx-auto max-w-4xl p-6 space-y-6">

        {/* Header */}
        <div className="flex items-start justify-between flex-wrap gap-3">
          <div>
            <h1 className="text-3xl font-bold text-gray-800">{student.name}</h1>
            <p className="text-gray-500 text-sm mt-1">Student ID: {student.id}</p>
          </div>
          <div className="flex items-center gap-3">
            {riskLabel && <RiskBadge label={riskLabel} size="lg" />}
            {confirmDelete ? (
              <div className="flex items-center gap-2 text-sm">
                <button onClick={handleDelete} disabled={deleting}
                  className="rounded bg-red-600 px-3 py-1 text-white hover:bg-red-700 disabled:opacity-50">
                  {deleting ? "Removing…" : "Yes, remove"}
                </button>
                <button onClick={() => setConfirmDelete(false)}
                  className="rounded border px-3 py-1 text-gray-600 hover:bg-gray-100">Cancel</button>
              </div>
            ) : (
              <button onClick={() => setConfirmDelete(true)}
                className="rounded border border-red-300 px-3 py-1 text-sm text-red-600 hover:bg-red-50">
                🗑 Remove
              </button>
            )}
          </div>
        </div>

        {/* Failure probability banner */}
        {prediction && (
          <div className={`rounded-xl border-l-4 p-5 ${
            riskLabel === "high"   ? "border-red-500 bg-red-50" :
            riskLabel === "medium" ? "border-yellow-500 bg-yellow-50" :
                                     "border-green-500 bg-green-50"}`}>
            <p className="text-xs uppercase tracking-wide font-semibold text-gray-500 mb-1">
              Failure Probability (P(High Risk))
            </p>
            <p className={`text-5xl font-bold ${
              riskLabel === "high"   ? "text-red-600" :
              riskLabel === "medium" ? "text-yellow-600" : "text-green-600"}`}>
              {failurePct != null ? `${failurePct}%` : "—"}
            </p>
            {probas && (
              <div className="mt-3 flex flex-wrap gap-4 text-sm">
                <ProbBar label="Low Risk"    value={probas.low ?? 0}    color="green" />
                <ProbBar label="Medium Risk" value={probas.medium ?? 0} color="yellow" />
                <ProbBar label="High Risk"   value={probas.high ?? 0}   color="red" />
              </div>
            )}
          </div>
        )}

        {/* Stats grid — all 7 features */}
        <section className="grid grid-cols-2 gap-3 sm:grid-cols-4" aria-label="Student statistics">
          <StatCard label="Attendance"     value={student.attendance_percentage != null ? `${student.attendance_percentage}%` : "—"} />
          <StatCard label="Midterm Score"  value={student.midterm_score ?? "—"} />
          <StatCard label="Quiz Average"   value={student.quiz_average ?? "—"} />
          <StatCard label="Assignment Avg" value={student.assignment_average ?? "—"} />
        </section>
        <section className="grid grid-cols-3 gap-3" aria-label="Additional metrics">
          <StatCard label="Participation"  value={student.participation_score != null ? `${student.participation_score} / 10` : "—"} />
          <StatCard label="Study Hrs/Week" value={student.study_hours_per_week != null ? `${student.study_hours_per_week} hrs` : "—"} />
          <StatCard label="Previous GPA"   value={student.previous_gpa ?? "—"} />
        </section>

        {/* Why flagged — explanation */}
        {explanation && (
          <Card title="Why was this student flagged?">
            <StudentExplanationPanel explanation={explanation} />
          </Card>
        )}

        {/* SHAP feature importance */}
        {explanation?.features?.length > 0 && (
          <Card title="Risk Factor Importance (SHAP Values)">
            <p className="mb-3 text-xs text-gray-500">
              Each bar shows how much a feature pushes the prediction toward (red) or away from (green) high failure risk.
            </p>
            <SHAPChart features={explanation.features} values={explanation.shap_values} />
          </Card>
        )}

        {/* Risk history trend */}
        {history.length > 0 && (
          <Card title="Failure Risk Trend Over Time">
            <p className="mb-3 text-xs text-gray-500">
              Tracks P(high risk) across all prediction snapshots. Rising trend = worsening risk.
            </p>
            <RiskHistoryChart history={history} />
          </Card>
        )}

        {/* Interventions */}
        <Card title="Recommended Interventions">
          <InterventionPanel interventions={interventions} />
        </Card>

      </main>
    </>
  );
}

function ProbBar({ label, value, color }) {
  const pct = Math.round(value * 100);
  const bar = color === "red" ? "bg-red-400" : color === "yellow" ? "bg-yellow-400" : "bg-green-500";
  return (
    <div className="flex-1 min-w-24">
      <div className="flex justify-between text-xs mb-0.5">
        <span className="text-gray-600">{label}</span>
        <span className="font-semibold">{pct}%</span>
      </div>
      <div className="h-1.5 bg-gray-200 rounded-full overflow-hidden">
        <div className={`h-1.5 ${bar} rounded-full`} style={{ width: `${pct}%` }} />
      </div>
    </div>
  );
}

function StatCard({ label, value }) {
  return (
    <div className="rounded-xl border bg-white p-4 shadow-sm">
      <p className="text-xs uppercase text-gray-500 tracking-wide">{label}</p>
      <p className="mt-1 text-2xl font-bold text-gray-800">{value}</p>
    </div>
  );
}

function Card({ title, children }) {
  return (
    <section className="rounded-xl border bg-white p-5 shadow-sm">
      <h2 className="mb-3 text-base font-semibold text-gray-800">{title}</h2>
      {children}
    </section>
  );
}

function LoadingSkeleton() {
  return (
    <div className="mx-auto max-w-4xl p-6 space-y-4 animate-pulse">
      <div className="h-10 w-64 bg-gray-200 rounded" />
      <div className="h-28 bg-gray-100 rounded-xl" />
      <div className="grid grid-cols-4 gap-3">
        {[...Array(4)].map((_, i) => <div key={i} className="h-20 bg-gray-100 rounded-xl" />)}
      </div>
      <div className="h-48 bg-gray-100 rounded-xl" />
      <div className="h-64 bg-gray-100 rounded-xl" />
      <div className="h-48 bg-gray-100 rounded-xl" />
    </div>
  );
}
