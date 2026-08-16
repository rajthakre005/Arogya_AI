/**
 * Arogya AI — API Client
 * Handles all communication with the FastAPI backend
 */

const API_BASE = '/api';

/**
 * Check if the backend API is running
 */
export async function checkApiHealth() {
  try {
    const res = await fetch(`${API_BASE}/health`, { signal: AbortSignal.timeout(3000) });
    return res.ok;
  } catch {
    return false;
  }
}

/**
 * Execute the full Arogya AI workflow
 */
export async function executeWorkflow(query) {
  const res = await fetch(`${API_BASE}/execute-workflow`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ query }),
  });
  if (!res.ok) throw new Error(`API Error: ${res.status}`);
  return res.json();
}

/**
 * Add a medication
 */
export async function addMedication(data) {
  const res = await fetch(`${API_BASE}/add-medication`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  });
  if (!res.ok) throw new Error(`API Error: ${res.status}`);
  return res.json();
}

/**
 * List all active medications
 */
export async function getMedications() {
  const res = await fetch(`${API_BASE}/medications`);
  if (!res.ok) throw new Error(`API Error: ${res.status}`);
  return res.json();
}

/**
 * Delete a medication by ID
 */
export async function deleteMedication(id) {
  const res = await fetch(`${API_BASE}/medications/${id}`, { method: 'DELETE' });
  if (!res.ok) throw new Error(`API Error: ${res.status}`);
  return res.json();
}

/**
 * Record daily health metrics
 */
export async function recordMetrics(data) {
  const res = await fetch(`${API_BASE}/record-metrics`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  });
  if (!res.ok) throw new Error(`API Error: ${res.status}`);
  return res.json();
}

/**
 * Get metrics summary for the last N days
 */
export async function getMetricsSummary(days = 7) {
  const res = await fetch(`${API_BASE}/metrics-summary?days=${days}`);
  if (!res.ok) throw new Error(`API Error: ${res.status}`);
  return res.json();
}

/**
 * Delete a health metric record by ID
 */
export async function deleteMetric(id) {
  const res = await fetch(`${API_BASE}/metrics/${id}`, { method: 'DELETE' });
  if (!res.ok) throw new Error(`API Error: ${res.status}`);
  return res.json();
}

/**
 * Add a health goal
 */
export async function addHealthGoal(data) {
  const res = await fetch(`${API_BASE}/add-health-goal`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  });
  if (!res.ok) throw new Error(`API Error: ${res.status}`);
  return res.json();
}

/**
 * Get all active health goals
 */
export async function getHealthGoals() {
  const res = await fetch(`${API_BASE}/health-goals`);
  if (!res.ok) throw new Error(`API Error: ${res.status}`);
  return res.json();
}

/**
 * Delete a health goal by ID
 */
export async function deleteHealthGoal(id) {
  const res = await fetch(`${API_BASE}/health-goals/${id}`, { method: 'DELETE' });
  if (!res.ok) throw new Error(`API Error: ${res.status}`);
  return res.json();
}

/**
 * Delete all health data
 */
export async function deleteHealthData() {
  const res = await fetch(`${API_BASE}/delete-health-data`, { method: 'DELETE' });
  if (!res.ok) throw new Error(`API Error: ${res.status}`);
  return res.json();
}
