import { useEffect, useState, useMemo } from "react";
import { Link } from "react-router-dom";
import Navbar from "../components/Navbar";
import UploadCSV from "../components/UploadCSV";
import RiskBadge from "../components/RiskBadge";
import { getStudents, deleteStudent, deleteAllStudents } from "../services/api";

const PAGE_SIZE = 20;

function getReason(s) {
  if (s.previous_gpa != null && s.previous_gpa < 2.0) return "Low GPA";
  if (s.attendance_percentage != null && s.attendance_percentage < 70) return "Low Attendance";
  if (s.quiz_average != null && s.quiz_average < 60) return "Poor Quiz Performance";
  if (s.midterm_score != null && s.midterm_score < 55) return "Low Midterm Score";
  if (s.study_hours_per_week != null && s.study_hours_per_week < 8) return "Low Study Hours";
  return "—";
}

export default function Students() {
  const [students, setStudents]         = useState([]);
  const [loading, setLoading]           = useState(true);
  const [search, setSearch]             = useState("");
  const [filterRisk, setFilterRisk]     = useState("all");
  const [page, setPage]                 = useState(1);
  const [confirmClear, setConfirmClear] = useState(false);
  const [clearing, setClearing]         = useState(false);

  function reload() {
    setLoading(true);
    getStudents().then(setStudents).finally(() => setLoading(false));
  }

  useEffect(reload, []);
  useEffect(() => setPage(1), [search, filterRisk]);

  async function handleDeleteOne(id) {
    await deleteStudent(id);
    setStudents((prev) => prev.filter((s) => s.id !== id));
  }

  async function handleClearAll() {
    setClearing(true);
    try { await deleteAllStudents(); setStudents([]); }
    finally { setClearing(false); setConfirmClear(false); }
  }

  const filtered = useMemo(() => {
    let list = [...students];
    if (filterRisk !== "all") list = list.filter((s) => s.risk_label === filterRisk);
    if (search.trim()) {
      const q = search.toLowerCase();
      list = list.filter((s) => s.name.toLowerCase().includes(q) || String(s.id).includes(q));
    }
    return list;
  }, [students, search, filterRisk]);

  const totalPages = Math.max(1, Math.ceil(filtered.length / PAGE_SIZE));
  const paginated  = filtered.slice((page - 1) * PAGE_SIZE, page * PAGE_SIZE);

  return (
    <>
      <Navbar />
      <main className="mx-auto max-w-5xl p-6">

        <div className="mb-5 flex items-center justify-between flex-wrap gap-3">
          <div>
            <h1 className="text-2xl font-bold text-gray-800">Students</h1>
            {students.length > 0 && (
              <p className="text-sm text-gray-500 mt-0.5">{students.length} total records</p>
            )}
          </div>
          <div className="flex items-center gap-3">
            <UploadCSV onSuccess={reload} />
            {students.length > 0 && (
              confirmClear ? (
                <div className="flex items-center gap-2 text-sm">
                  <span className="text-gray-500">Remove all {students.length}?</span>
                  <button onClick={handleClearAll} disabled={clearing}
                    className="rounded bg-red-600 px-3 py-1 text-white text-xs hover:bg-red-700 disabled:opacity-50">
                    {clearing ? "Clearing…" : "Yes"}
                  </button>
                  <button onClick={() => setConfirmClear(false)}
                    className="rounded border px-3 py-1 text-gray-600 text-xs hover:bg-gray-100">Cancel</button>
                </div>
              ) : (
                <button onClick={() => setConfirmClear(true)}
                  className="rounded border border-red-300 px-3 py-1 text-xs text-red-600 hover:bg-red-50">
                  Clear All
                </button>
              )
            )}
          </div>
        </div>

        {/* Search + filter */}
        <div className="mb-4 flex flex-wrap gap-3">
          <input
            type="search"
            placeholder="Search by student name or ID"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="flex-1 min-w-48 rounded border px-3 py-2 text-sm focus:outline-none focus:ring-1 focus:ring-blue-400"
          />
          <select value={filterRisk} onChange={(e) => setFilterRisk(e.target.value)}
            className="rounded border px-3 py-2 text-sm focus:outline-none">
            <option value="all">All Risk Levels</option>
            <option value="high">High Risk</option>
            <option value="medium">Medium Risk</option>
            <option value="low">Low Risk</option>
          </select>
        </div>

        {/* Table */}
        {loading ? (
          <div className="space-y-2 animate-pulse">
            {[...Array(8)].map((_, i) => <div key={i} className="h-11 bg-gray-100 rounded" />)}
          </div>
        ) : filtered.length === 0 ? (
          <div className="rounded-lg border bg-white p-10 text-center">
            <p className="text-gray-400 text-sm">No students found.</p>
          </div>
        ) : (
          <>
            <div className="overflow-x-auto rounded-lg border bg-white">
              <table className="w-full border-collapse text-sm">
                <thead>
                  <tr className="bg-gray-50 text-left text-xs uppercase tracking-wide text-gray-500">
                    <th className="p-3">ID</th>
                    <th className="p-3">Name</th>
                    <th className="p-3">Risk Level</th>
                    <th className="p-3">GPA</th>
                    <th className="p-3">Attendance</th>
                    <th className="p-3">Reason</th>
                    <th className="p-3" />
                  </tr>
                </thead>
                <tbody>
                  {paginated.map((s) => (
                    <StudentRow key={s.id} student={s} reason={getReason(s)} onDelete={handleDeleteOne} />
                  ))}
                </tbody>
              </table>
            </div>

            {totalPages > 1 && (
              <div className="mt-3 flex items-center justify-between text-sm text-gray-500">
                <span>
                  {(page - 1) * PAGE_SIZE + 1}–{Math.min(page * PAGE_SIZE, filtered.length)} of {filtered.length}
                </span>
                <div className="flex gap-1">
                  <button onClick={() => setPage((p) => Math.max(1, p - 1))} disabled={page === 1}
                    className="rounded border px-3 py-1 disabled:opacity-40 hover:bg-gray-50">← Prev</button>
                  {Array.from({ length: Math.min(totalPages, 5) }, (_, i) => i + 1).map((n) => (
                    <button key={n} onClick={() => setPage(n)}
                      className={`rounded border px-3 py-1 ${page === n ? "bg-blue-600 text-white border-blue-600" : "hover:bg-gray-50"}`}>
                      {n}
                    </button>
                  ))}
                  {totalPages > 5 && <span className="px-1">…</span>}
                  <button onClick={() => setPage((p) => Math.min(totalPages, p + 1))} disabled={page === totalPages}
                    className="rounded border px-3 py-1 disabled:opacity-40 hover:bg-gray-50">Next →</button>
                </div>
              </div>
            )}
          </>
        )}
      </main>
    </>
  );
}

function StudentRow({ student: s, reason, onDelete }) {
  const [confirming, setConfirming] = useState(false);

  return (
    <tr className="border-t hover:bg-gray-50 transition-colors">
      <td className="p-3 text-gray-400 text-xs">{s.id}</td>
      <td className="p-3">
        <Link to={`/students/${s.id}`} className="font-medium text-blue-600 hover:underline">
          {s.name}
        </Link>
      </td>
      <td className="p-3"><RiskBadge label={s.risk_label} /></td>
      <td className="p-3 text-gray-700">{s.previous_gpa ?? "—"}</td>
      <td className="p-3 text-gray-700">{s.attendance_percentage != null ? `${s.attendance_percentage}%` : "—"}</td>
      <td className="p-3 text-xs text-gray-500">{reason}</td>
      <td className="p-3 text-right">
        {confirming ? (
          <div className="flex justify-end gap-2 text-xs">
            <button onClick={() => onDelete(s.id)} className="rounded bg-red-600 px-2 py-0.5 text-white hover:bg-red-700">Remove</button>
            <button onClick={() => setConfirming(false)} className="text-gray-400 hover:text-gray-600">Cancel</button>
          </div>
        ) : (
          <button onClick={() => setConfirming(true)} className="text-gray-300 hover:text-red-400 text-base" title="Remove">✕</button>
        )}
      </td>
    </tr>
  );
}
