import { useRef, useState } from "react";
import { uploadStudents } from "../services/api";

const REQUIRED_COLS = [
  "attendance_percentage",
  "quiz_average",
  "assignment_average",
  "midterm_score",
  "participation_score",
  "study_hours_per_week",
  "previous_gpa",
];

function validateCsvColumns(text) {
  // Strip BOM if present, take the first non-empty line
  const clean = text.replace(/^\uFEFF/, "");
  const firstLine = clean.split(/\r?\n/).find((l) => l.trim()) ?? "";
  const cols = firstLine.split(",").map((c) => c.trim().toLowerCase().replace(/["\s]/g, ""));
  const missing = REQUIRED_COLS.filter((r) => !cols.includes(r));
  return missing;
}

export default function UploadCSV({ onSuccess }) {
  const inputRef  = useRef(null);
  const [status, setStatus]   = useState(null);
  const [isError, setIsError] = useState(false);
  const [loading, setLoading] = useState(false);

  async function handleChange(e) {
    const file = e.target.files[0];
    if (!file) return;

    // Basic file type check
    if (!file.name.endsWith(".csv")) {
      setIsError(true);
      setStatus("Invalid file type — please upload a .csv file");
      if (inputRef.current) inputRef.current.value = "";
      return;
    }

    // Client-side column pre-validation — read enough to capture the full header line
    const preview = await file.slice(0, 2048).text();
    const missing = validateCsvColumns(preview);
    if (missing.length > 0) {
      setIsError(true);
      setStatus(`Missing columns: ${missing.join(", ")}`);
      if (inputRef.current) inputRef.current.value = "";
      return;
    }

    setLoading(true);
    setIsError(false);
    setStatus("Uploading and running predictions…");

    try {
      const result = await uploadStudents(file);
      setStatus(`✓ ${result.message}`);
      setIsError(false);
      onSuccess?.();
    } catch (err) {
      setIsError(true);
      // Show the backend's detail message if available
      setStatus(`Upload failed — ${err.message}`);
    } finally {
      setLoading(false);
      if (inputRef.current) inputRef.current.value = "";
    }
  }

  return (
    <div className="rounded-xl border-2 border-dashed border-blue-300 bg-blue-50 p-8 text-center">
      <div className="mb-3 text-4xl">📂</div>
      <p className="mb-1 text-lg font-semibold text-gray-700">Upload Student Data</p>
      <p className="mb-2 text-sm text-gray-500">
        Upload a <strong>.csv</strong> file with the following columns:
      </p>
      <div className="mb-3 mx-auto max-w-lg flex flex-wrap justify-center gap-1">
        {REQUIRED_COLS.map((col) => (
          <code key={col} className="rounded bg-white border px-2 py-0.5 text-xs text-blue-700">
            {col}
          </code>
        ))}
      </div>
      <p className="mb-5 text-xs text-gray-400">
        Optional columns: <code className="bg-gray-100 px-1 rounded">id</code> (student ID from your system), <code className="bg-gray-100 px-1 rounded">name</code>
      </p>

      <label
        htmlFor="csv-upload"
        className={`inline-flex items-center gap-2 cursor-pointer rounded-lg px-6 py-3 text-sm font-medium text-white transition
          ${loading ? "bg-blue-400 cursor-not-allowed" : "bg-blue-600 hover:bg-blue-700"}`}
      >
        {loading ? (
          <>
            <svg className="animate-spin h-4 w-4 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
              <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"/>
              <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8z"/>
            </svg>
            Processing…
          </>
        ) : "Choose CSV File"}
      </label>
      <input
        id="csv-upload"
        ref={inputRef}
        type="file"
        accept=".csv"
        onChange={handleChange}
        disabled={loading}
        className="sr-only"
        aria-label="Upload student CSV file"
      />

      {status && (
        <div className={`mt-4 inline-flex items-center gap-2 rounded-lg px-4 py-2 text-sm font-medium
          ${isError ? "bg-red-100 text-red-700" : "bg-green-100 text-green-700"}`}>
          <span>{isError ? "⚠" : "✓"}</span>
          <span>{status}</span>
        </div>
      )}
    </div>
  );
}
