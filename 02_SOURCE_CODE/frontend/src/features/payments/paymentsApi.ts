import { apiRequest } from "../../lib/api";

export type PaymentStatus = "DRAFT" | "BLOCKED" | "PENDING_APPROVAL" | "PENDING_SECOND_APPROVAL" | "APPROVED" | "REJECTED";

export const STATUS_LABELS: Record<PaymentStatus, string> = {
  DRAFT: "Borrador",
  BLOCKED: "Bloqueada",
  PENDING_APPROVAL: "Pendiente de aprobación",
  PENDING_SECOND_APPROVAL: "Pendiente de segunda aprobación",
  APPROVED: "Aprobada",
  REJECTED: "Rechazada",
};

export type Assessment = {
  risk_level: "LOW" | "HIGH";
  decision: "ALLOW_TO_APPROVAL" | "BLOCK";
  findings: { rule: string; code: string; severity: "BLOCKING" | "INFO"; description: string }[];
  required_approvals: number;
  created_at: string;
};

export type Decision = {
  approver_id: string;
  approver_name: string;
  decision: "APPROVED" | "REJECTED";
  reason: string | null;
  decided_at: string;
};

export type PaymentRequest = {
  id: string;
  supplier_id: string;
  supplier_name: string;
  invoice_number: string;
  /** Decimal string: never converted to a number except to display it. */
  amount: string;
  currency: "EUR";
  invoice_date: string;
  due_date: string | null;
  beneficiary_iban_masked: string;
  description: string | null;
  status: PaymentStatus;
  created_by: string;
  created_by_name: string;
  created_at: string;
  submitted_at: string | null;
  assessments: Assessment[];
  decisions: Decision[];
};

export type PaymentRequestCreate = {
  supplier_id: string;
  invoice_number: string;
  amount: string;
  currency: "EUR";
  invoice_date: string;
  due_date: string | null;
  beneficiary_iban: string;
  description: string | null;
};

export type PaymentRequestUpdate = Partial<Omit<PaymentRequestCreate, "currency">>;

type PaymentRequestList = { items: PaymentRequest[]; total: number };

export function listPaymentRequests(params: { status?: string; supplierId?: string; limit: number; offset?: number }): Promise<PaymentRequestList> {
  const query = new URLSearchParams({ limit: String(params.limit), offset: String(params.offset ?? 0) });
  if (params.status) query.set("status", params.status);
  if (params.supplierId) query.set("supplier_id", params.supplierId);
  return apiRequest(`/payment-requests?${query}`);
}

export function getPaymentRequest(id: string): Promise<PaymentRequest> {
  return apiRequest(`/payment-requests/${id}`);
}

export function createPaymentRequest(data: PaymentRequestCreate): Promise<PaymentRequest> {
  return apiRequest("/payment-requests", { method: "POST", body: data });
}

export function updatePaymentRequest(id: string, data: PaymentRequestUpdate): Promise<PaymentRequest> {
  return apiRequest(`/payment-requests/${id}`, { method: "PATCH", body: data });
}

export function submitPaymentRequest(id: string): Promise<PaymentRequest> {
  return apiRequest(`/payment-requests/${id}/submit`, { method: "POST" });
}

export function reassessPaymentRequest(id: string): Promise<PaymentRequest> {
  return apiRequest(`/payment-requests/${id}/reassess`, { method: "POST" });
}

export function approvePaymentRequest(id: string, note: string): Promise<PaymentRequest> {
  return apiRequest(`/payment-requests/${id}/approve`, { method: "POST", body: { note: note || null } });
}

export function rejectPaymentRequest(id: string, reason: string): Promise<PaymentRequest> {
  return apiRequest(`/payment-requests/${id}/reject`, { method: "POST", body: { reason } });
}

export function formatAmount(amount: string): string {
  return Number(amount).toLocaleString("es-ES", { style: "currency", currency: "EUR" });
}

/** Dates without time are formatted as they are, so that the time zone cannot move them to another day. */
export function formatDate(date: string): string {
  return date.split("-").reverse().join("/");
}
