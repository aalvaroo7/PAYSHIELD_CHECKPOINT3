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
  supplier: "Proveedor",
  supplier_bank_account: "Cuenta bancaria",
  payment_request: "Solicitud",
  user: "Usuario",
  organization: "Organización",
};

const EVENT_LABELS: Record<string, string> = {
  SUPPLIER_CREATED: "Alta de proveedor",
  SUPPLIER_UPDATED: "Proveedor modificado",
  SUPPLIER_BANK_ACCOUNT_CHANGED: "Cuenta bancaria cambiada",
  SUPPLIER_BANK_ACCOUNT_VERIFIED: "Cuenta bancaria verificada",
  BANK_ACCOUNT_REGISTERED: "Cuenta bancaria registrada",
  BANK_ACCOUNT_VERIFIED: "Cuenta bancaria verificada",
  BANK_ACCOUNT_REJECTED: "Cuenta bancaria rechazada",
  PAYMENT_REQUEST_CREATED: "Borrador creado",
  PAYMENT_REQUEST_UPDATED: "Borrador modificado",
  PAYMENT_REQUEST_DUPLICATE_ATTEMPT: "Intento de factura duplicada",
  PAYMENT_REQUEST_SUBMITTED: "Solicitud enviada",
  PAYMENT_REQUEST_ASSESSED: "Riesgo evaluado",
  PAYMENT_REQUEST_REASSESSED: "Riesgo reevaluado",
  PAYMENT_REQUEST_BLOCKED: "Solicitud bloqueada",
  PAYMENT_REQUEST_APPROVED: "Aprobación registrada",
  PAYMENT_REQUEST_REJECTED: "Solicitud rechazada",
  USER_CREATED: "Alta de usuario",
  USER_DEACTIVATED: "Usuario desactivado",
  USER_REACTIVATED: "Usuario reactivado",
  APPROVAL_THRESHOLD_CHANGED: "Umbral de aprobación cambiado",
};

/** Only these fields are shown: the rest are internal identifiers or repeat other columns. */
const DETAIL_LABELS: Record<string, string> = {
  supplier_code: "Código",
  iban_masked: "IBAN",
  beneficiary_iban_masked: "IBAN",
  bank_iban_masked: "IBAN",
  amount: "Importe (EUR)",
  changed_fields: "Campos",
  findings: "Motivos",
  approval: "Aprobación n.º",
  required_approvals: "Aprobaciones necesarias",
  previous_status: "Estado anterior",
  new_status: "Estado",
  role: "Rol",
  previous_threshold: "Umbral anterior (EUR)",
  new_threshold: "Umbral nuevo (EUR)",
};

const VALUE_LABELS: Record<string, string> = {
  ...STATUS_LABELS,
  UNVERIFIED_BANK_ACCOUNT: "cuenta sin verificar",
  IBAN_MISMATCH: "IBAN distinto",
  HIGH_AMOUNT: "importe alto",
  legal_name: "nombre legal",
  tax_id: "NIF/CIF",
  contact_email: "email",
  contact_phone: "teléfono",
  is_active: "activo",
  supplier_id: "proveedor",
  invoice_number: "número de factura",
  amount: "importe",
  invoice_date: "fecha",
  due_date: "vencimiento",
  beneficiary_iban: "IBAN",
  description: "descripción",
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
        if (isCurrent) setError(requestError instanceof Error ? requestError.message : "No se pudo cargar el historial.");
      });
    return () => { isCurrent = false; };
  }, [query]);

  function goToOffset(offset: number) {
    setQuery((current) => ({ ...current, offset }));
  }

  return <RoleShell user={user} onLogout={onLogout} className="payments-page" title="Auditoría" subtitle="Quién hizo qué y cuándo. El historial no puede modificarse ni borrarse desde la aplicación.">
    <div className="suppliers-toolbar"><div className="payments-toolbar">
      <label>Tipo<select value={query.entityType} onChange={(event) => setQuery({ entityType: event.target.value, offset: 0 })}>
        <option value="">Todos</option>
        {Object.entries(ENTITY_LABELS).map(([value, label]) => <option key={value} value={value}>{label}</option>)}
      </select></label>
    </div></div>

    {error && <p className="error-message" role="alert">{error}</p>}
    {!error && events === null && <p className="suppliers-empty">Cargando historial…</p>}
    {events?.length === 0 && <p className="suppliers-empty">No hay acciones registradas.</p>}

    {events !== null && events.length > 0 && <div className="suppliers-table-wrapper">
      <table className="suppliers-table">
        <thead><tr><th>Fecha</th><th>Persona</th><th>Acción</th><th>Sobre</th><th>Detalle</th></tr></thead>
        <tbody>{events.map((event) => <tr key={event.id}>
          <td>{new Date(event.created_at).toLocaleString("es-ES")}</td>
          <td>{event.actor_name ?? "Sistema"}</td>
          <td>{EVENT_LABELS[event.event_type] ?? event.event_type}</td>
          <td className="entity">{event.entity_label ?? "—"}<small>{ENTITY_LABELS[event.entity_type] ?? event.entity_type}</small></td>
          <td>{describe(event.metadata) || "—"}</td>
        </tr>)}</tbody>
      </table>
    </div>}

    {total > PAGE_SIZE && <div className="pagination">
      <button className="secondary-button" disabled={query.offset === 0} onClick={() => goToOffset(query.offset - PAGE_SIZE)}>Anterior</button>
      <span>{query.offset + 1}–{Math.min(query.offset + PAGE_SIZE, total)} de {total}</span>
      <button className="secondary-button" disabled={query.offset + PAGE_SIZE >= total} onClick={() => goToOffset(query.offset + PAGE_SIZE)}>Siguiente</button>
    </div>}
  </RoleShell>;
}
