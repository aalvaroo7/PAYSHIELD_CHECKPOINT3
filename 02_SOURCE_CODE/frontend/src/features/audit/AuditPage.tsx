import { useEffect, useState } from "react";
import { apiRequest } from "../../lib/api";
import { RoleShell } from "../../pages/RoleShell";
import type { RoleUser } from "../../pages/RoleShell";
import { STATUS_LABELS } from "../payments/paymentsApi";

const PAGE_SIZE = 20;

type AuditEvent = {
  id: string;
  actor_name: string | null;
  event_type: string;
  entity_type: string;
  entity_label: string | null;
  metadata: Record<string, unknown>;
  created_at: string;
};

const ENTITY_LABELS: Record<string, string> = {
  supplier: "Supplier",
  supplier_bank_account: "Bank account",
  payment_request: "Request",
  user: "User",
  organization: "Organization",
};

const EVENT_LABELS: Record<string, string> = {
  SUPPLIER_CREATED: "Supplier created",
  SUPPLIER_UPDATED: "Supplier updated",
  SUPPLIER_BANK_ACCOUNT_CHANGED: "Bank account changed",
  SUPPLIER_BANK_ACCOUNT_VERIFIED: "Bank account verified",
  BANK_ACCOUNT_REGISTERED: "Bank account registered",
  BANK_ACCOUNT_VERIFIED: "Bank account verified",
  BANK_ACCOUNT_REJECTED: "Bank account rejected",
  PAYMENT_REQUEST_CREATED: "Draft created",
  PAYMENT_REQUEST_UPDATED: "Draft updated",
  PAYMENT_REQUEST_DUPLICATE_ATTEMPT: "Duplicate invoice attempt",
  PAYMENT_REQUEST_SUBMITTED: "Request submitted",
  PAYMENT_REQUEST_ASSESSED: "Risk assessed",
  PAYMENT_REQUEST_REASSESSED: "Risk reassessed",
  PAYMENT_REQUEST_BLOCKED: "Request blocked",
  PAYMENT_REQUEST_APPROVED: "Approval recorded",
  PAYMENT_REQUEST_REJECTED: "Request rejected",
  USER_CREATED: "User created",
  USER_DEACTIVATED: "User deactivated",
  USER_REACTIVATED: "User reactivated",
  APPROVAL_THRESHOLD_CHANGED: "Approval threshold changed",
};

/** Only these fields are shown: the rest are internal identifiers or repeat other columns. */
const DETAIL_LABELS: Record<string, string> = {
  supplier_code: "Code",
  iban_masked: "IBAN",
  beneficiary_iban_masked: "IBAN",
  bank_iban_masked: "IBAN",
  amount: "Amount (EUR)",
  changed_fields: "Fields",
  findings: "Reasons",
  approval: "Approval no.",
  required_approvals: "Approvals required",
  previous_status: "Previous status",
  new_status: "Status",
  role: "Role",
  previous_threshold: "Previous threshold (EUR)",
  new_threshold: "New threshold (EUR)",
};

const VALUE_LABELS: Record<string, string> = {
  ...STATUS_LABELS,
  UNVERIFIED_BANK_ACCOUNT: "unverified account",
  IBAN_MISMATCH: "different IBAN",
  HIGH_AMOUNT: "high amount",
  legal_name: "legal name",
  tax_id: "tax ID",
  contact_email: "email",
  contact_phone: "phone",
  is_active: "active",
  supplier_id: "supplier",
  invoice_number: "invoice number",
  amount: "amount",
  invoice_date: "date",
  due_date: "due date",
  beneficiary_iban: "IBAN",
  description: "description",
};

function describe(metadata: Record<string, unknown>): string {
  return Object.entries(metadata)
    .filter(([key, value]) => key in DETAIL_LABELS && !(Array.isArray(value) && value.length === 0))
    .map(([key, value]) => {
      const values = (Array.isArray(value) ? value : [value]).map((item) => VALUE_LABELS[String(item)] ?? String(item));
      return `${DETAIL_LABELS[key]}: ${values.join(", ")}`;
    })
    .join(" · ");
}

export function AuditPage({ user, onLogout }: { user: RoleUser; onLogout: () => void }) {
  const [events, setEvents] = useState<AuditEvent[] | null>(null);
  const [total, setTotal] = useState(0);
  const [query, setQuery] = useState({ entityType: "", offset: 0 });
  const [error, setError] = useState("");

  useEffect(() => {
    let isCurrent = true;
    setError("");
    const params = new URLSearchParams({ limit: String(PAGE_SIZE), offset: String(query.offset) });
    if (query.entityType) params.set("entity_type", query.entityType);
    apiRequest<{ items: AuditEvent[]; total: number }>(`/audit-events?${params}`)
      .then((result) => {
        if (!isCurrent) return;
        setEvents(result.items);
        setTotal(result.total);
      })
      .catch((requestError: unknown) => {
        if (isCurrent) setError(requestError instanceof Error ? requestError.message : "Could not load the history.");
      });
    return () => { isCurrent = false; };
  }, [query]);

  function goToOffset(offset: number) {
    setQuery((current) => ({ ...current, offset }));
  }

  return <RoleShell user={user} onLogout={onLogout} className="payments-page" title="Audit" subtitle="Who did what, and when. The history cannot be changed or deleted from the application.">
    <div className="suppliers-toolbar"><div className="payments-toolbar">
      <label>Type<select value={query.entityType} onChange={(event) => setQuery({ entityType: event.target.value, offset: 0 })}>
        <option value="">All</option>
        {Object.entries(ENTITY_LABELS).map(([value, label]) => <option key={value} value={value}>{label}</option>)}
      </select></label>
    </div></div>

    {error && <p className="error-message" role="alert">{error}</p>}
    {!error && events === null && <p className="suppliers-empty">Loading history…</p>}
    {events?.length === 0 && <p className="suppliers-empty">No actions recorded.</p>}

    {events !== null && events.length > 0 && <div className="suppliers-table-wrapper">
      <table className="suppliers-table">
        <thead><tr><th>Date</th><th>Person</th><th>Action</th><th>Subject</th><th>Details</th></tr></thead>
        <tbody>{events.map((event) => <tr key={event.id}>
          <td>{new Date(event.created_at).toLocaleString("en-GB")}</td>
          <td>{event.actor_name ?? "System"}</td>
          <td>{EVENT_LABELS[event.event_type] ?? event.event_type}</td>
          <td className="entity">{event.entity_label ?? "—"}<small>{ENTITY_LABELS[event.entity_type] ?? event.entity_type}</small></td>
          <td>{describe(event.metadata) || "—"}</td>
        </tr>)}</tbody>
      </table>
    </div>}

    {total > PAGE_SIZE && <div className="pagination">
      <button className="secondary-button" disabled={query.offset === 0} onClick={() => goToOffset(query.offset - PAGE_SIZE)}>Previous</button>
      <span>{query.offset + 1}–{Math.min(query.offset + PAGE_SIZE, total)} of {total}</span>
      <button className="secondary-button" disabled={query.offset + PAGE_SIZE >= total} onClick={() => goToOffset(query.offset + PAGE_SIZE)}>Next</button>
    </div>}
  </RoleShell>;
}
