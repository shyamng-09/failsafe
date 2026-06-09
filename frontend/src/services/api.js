const BASE_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

function authHeaders() {
  const token = localStorage.getItem("token");
  return token ? { Authorization: `Bearer ${token}` } : {};
}

async function request(path, options = {}) {
  const res = await fetch(`${BASE_URL}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...authHeaders(),
      ...options.headers,
    },
    ...options,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail ?? `HTTP ${res.status}`);
  }
  if (res.status === 204) return null;
  return res.json();
}

// ── Auth ──────────────────────────────────────────────────────────────────────
export const login = (username, password) =>
  request("/auth/login", {
    method: "POST",
    body: JSON.stringify({ username, password }),
  });

// ── Students ──────────────────────────────────────────────────────────────────
export const getStudents  = ()    => request("/students/");
export const getStudent   = (id)  => request(`/students/${id}`);
export const deleteStudent    = (id) => request(`/students/${id}`, { method: "DELETE" });
export const deleteAllStudents = () => request("/students/",        { method: "DELETE" });

export async function uploadStudents(file) {
  const form = new FormData();
  form.append("file", file);
  const res = await fetch(`${BASE_URL}/students/upload`, {
    method: "POST",
    headers: authHeaders(),
    body: form,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail ?? `HTTP ${res.status}`);
  }
  return res.json();
}

// ── Predictions ───────────────────────────────────────────────────────────────
export const getPrediction = (studentId) => request(`/predictions/${studentId}`);

// ── Explanations (SHAP) ───────────────────────────────────────────────────────
export const getExplanation = (studentId) => request(`/explanations/${studentId}`);

// ── Interventions ─────────────────────────────────────────────────────────────
export const getInterventions = (studentId) => request(`/interventions/${studentId}`);

export const updateIntervention = (interventionId, status) =>
  request(`/interventions/${interventionId}`, {
    method: "PATCH",
    body: JSON.stringify({ status }),
  });

// ── Risk History ──────────────────────────────────────────────────────────────
export const getRiskHistory = (studentId) => request(`/risk-history/${studentId}`);
