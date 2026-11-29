import type {
  ComplianceResponse,
  DealerOption,
  DealerReport,
  NcpItemSpec,
  OwnProductSpec,
  SubmissionRecord,
  UserSession,
} from "./types";

export const API_BASE =
  process.env.NEXT_PUBLIC_API_URL?.replace(/\/$/, "") || "http://127.0.0.1:8000";

function getHeaders(userId?: number): HeadersInit {
  const headers: Record<string, string> = { "Content-Type": "application/json" };
  if (userId) headers["X-Telegram-User-Id"] = String(userId);
  return headers;
}

export async function fetchSession(adminId?: number): Promise<UserSession> {
  const qs = adminId ? `?admin_id=${adminId}` : "";
  const res = await fetch(`${API_BASE}/api/me${qs}`, { headers: getHeaders(adminId) });
  if (!res.ok) throw new Error("Failed to load session");
  return res.json();
}

export async function fetchCatalog(): Promise<{
  ownProducts: OwnProductSpec[];
  ncpItems: NcpItemSpec[];
  dealers: DealerOption[];
  meta: Record<string, unknown>;
}> {
  const res = await fetch(`${API_BASE}/api/reports/catalog`);
  if (!res.ok) throw new Error("Failed to load catalog");
  return res.json();
}

export async function fetchDealerReport(dealer = "ALL"): Promise<DealerReport> {
  const res = await fetch(`${API_BASE}/api/reports/summary?dealer=${encodeURIComponent(dealer)}`);
  if (!res.ok) throw new Error("Failed to load report");
  return res.json();
}

export async function updateReportOverride(
  dealer: string,
  payload: {
    location?: string;
    move_overrides?: Record<string, number | null>;
    issues?: string[];
    suggestions?: string[];
    comparison_own_products?: string[];
  }
): Promise<{ ok: boolean; report: DealerReport }> {
  const res = await fetch(`${API_BASE}/api/reports/overrides/${encodeURIComponent(dealer)}`, {
    method: "PUT",
    headers: getHeaders(),
    body: JSON.stringify(payload),
  });
  if (!res.ok) throw new Error("Failed to save override");
  return res.json();
}

export async function resetDealerMoveOverrides(
  dealer: string
): Promise<{ ok: boolean; report: DealerReport }> {
  const res = await fetch(`${API_BASE}/api/reports/overrides/${encodeURIComponent(dealer)}/moves`, {
    method: "DELETE",
  });
  if (!res.ok) throw new Error("Failed to reset move overrides");
  return res.json();
}

export async function fetchCompliance(params?: {
  region?: string;
  status?: string;
  q?: string;
}): Promise<ComplianceResponse> {
  const qs = new URLSearchParams();
  if (params?.region && params.region !== "ALL") qs.set("region", params.region);
  if (params?.status && params.status !== "ALL") qs.set("status", params.status);
  if (params?.q) qs.set("q", params.q);
  const res = await fetch(`${API_BASE}/api/reports/compliance?${qs.toString()}`);
  if (!res.ok) throw new Error("Failed to load compliance");
  return res.json();
}

export async function fetchMapOutlets(dealer = "ALL"): Promise<{
  total: number;
  outlets: Array<Record<string, unknown>>;
}> {
  const qs = dealer && dealer !== "ALL" ? `?dealer=${encodeURIComponent(dealer)}` : "";
  const res = await fetch(`${API_BASE}/api/map/outlets${qs}`);
  if (!res.ok) throw new Error("Failed to load map outlets");
  return res.json();
}

export async function fetchSubmissions(userId?: number): Promise<{ items: SubmissionRecord[] }> {
  const res = await fetch(`${API_BASE}/api/submissions`, { headers: getHeaders(userId) });
  if (!res.ok) throw new Error("Failed to load submissions");
  return res.json();
}

export async function createSubmission(
  payload: Record<string, unknown>,
  userId?: number
): Promise<{ ok: boolean; id: string; item: SubmissionRecord }> {
  const res = await fetch(`${API_BASE}/api/submissions`, {
    method: "POST",
    headers: getHeaders(userId),
    body: JSON.stringify(payload),
  });
  if (!res.ok) throw new Error("Failed to submit survey");
  return res.json();
}

export async function deleteSubmission(id: string): Promise<void> {
  const res = await fetch(`${API_BASE}/api/submissions/${encodeURIComponent(id)}`, {
    method: "DELETE",
  });
  if (!res.ok) throw new Error("Failed to delete submission");
}

export function getExcelExportUrl(dealer = "ALL"): string {
  return `${API_BASE}/api/reports/export/excel?dealer=${encodeURIComponent(dealer)}`;
}
