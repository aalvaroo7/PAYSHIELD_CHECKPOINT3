import { useEffect, useRef, useState } from "react";
import { FormDialog, text } from "../../components/FormDialog";
import type { RoleUser } from "../../pages/RoleShell";
import type { Supplier } from "../suppliers/suppliersApi";
import {
  STATUS_LABELS,
  approvePaymentRequest,
  createPaymentRequest,
  formatAmount,
  formatDate,
  getPaymentRequest,
  reassessPaymentRequest,
  rejectPaymentRequest,
  submitPaymentRequest,
  updatePaymentRequest,
} from "./paymentsApi";
import type { PaymentRequest, PaymentStatus } from "./paymentsApi";

const RESULT_MESSAGES: Record<PaymentStatus, string> = {
  DRAFT: "La solicitud sigue en borrador.",
  BLOCKED: "La solicitud está bloqueada. Revisa los motivos.",
  PENDING_APPROVAL: "La solicitud está pendiente de aprobación.",
  PENDING_SECOND_APPROVAL: "La solicitud necesita la aprobación de otra persona.",
  APPROVED: "Solicitud aprobada.",
  REJECTED: "Solicitud rechazada.",
};

/** Creates a draft, or edits the given one. */
export function PaymentFormDialog({ request, suppliers, onClose, onSaved }: {
  request?: PaymentRequest;
  suppliers: Supplier[];
  onClose: () => void;
  onSaved: (message: string) => void;
}) {
  async function handleSubmit(data: FormData) {
    const details = {
      supplier_id: text(data, "supplier_id"),
      invoice_number: text(data, "invoice_number"),
      amount: text(data, "amount"),
      invoice_date: text(data, "invoice_date"),
      due_date: text(data, "due_date") || null,
      description: text(data, "description") || null,
    };
    const iban = text(data, "beneficiary_iban");
    if (request) {
      await updatePaymentRequest(request.id, iban ? { ...details, beneficiary_iban: iban } : details);
      onSaved("Borrador actualizado.");
    } else {
      await createPaymentRequest({ ...details, currency: "EUR", beneficiary_iban: iban });
      onSaved("Borrador guardado. Ábrelo para revisarlo y enviarlo.");
    }
  }

  return <FormDialog title={request ? "Editar borrador" : "Nueva solicitud"} submitLabel="Guardar borrador" onSubmit={handleSubmit} onClose={onClose}>
    <label>Proveedor<select name="supplier_id" defaultValue={request?.supplier_id ?? ""} required>
      <option value="" disabled>Selecciona…</option>
      {suppliers.filter((supplier) => supplier.is_active || supplier.id === request?.supplier_id).map((supplier) => <option key={supplier.id} value={supplier.id}>{supplier.supplier_code} · {supplier.legal_name}</option>)}
    </select></label>
    <label>Número de factura<input name="invoice_number" defaultValue={request?.invoice_number} maxLength={80} required /></label>
    <label>Importe (EUR)<input name="amount" type="number" min="0.01" step="0.01" defaultValue={request?.amount} required /></label>
    <label>Fecha de la factura<input name="invoice_date" type="date" defaultValue={request?.invoice_date} required /></label>
    <label>Vencimiento (opcional)<input name="due_date" type="date" defaultValue={request?.due_date ?? ""} /></label>
    <label>IBAN que figura en la factura<input name="beneficiary_iban" autoComplete="off" maxLength={50} placeholder={request ? `Sin cambios: ${request.beneficiary_iban_masked}` : "ES00 0000 0000 0000 0000 0000"} required={!request} /></label>
    <label>Descripción (opcional)<textarea name="description" rows={3} defaultValue={request?.description ?? ""} maxLength={1000} /></label>
  </FormDialog>;
}

export function PaymentDetailDialog({ request, user, onClose, onEdit, onSaved }: {
  request: PaymentRequest;
  user: RoleUser;
  onClose: () => void;
  onEdit: () => void;
  onSaved: (message: string) => void;
}) {
  const dialogRef = useRef<HTMLDialogElement>(null);
  const [current, setCurrent] = useState(request);
  const [error, setError] = useState("");
  const [isSaving, setIsSaving] = useState(false);
  const [comment, setComment] = useState("");
  const [latest, ...previous] = current.assessments;

  // Only hides unavailable actions: the backend is what enforces these permissions.
  const isCreator = current.created_by === user.id;
  const canManage = user.role === "ADMIN" || user.role === "OPERATOR";
  const canDecide = user.role === "APPROVER" && !isCreator && !current.decisions.some((item) => item.approver_id === user.id);
  const isPending = current.status === "PENDING_APPROVAL" || current.status === "PENDING_SECOND_APPROVAL";
  const canReject = canDecide && (isPending || current.status === "BLOCKED");

  useEffect(() => {
    if (dialogRef.current && !dialogRef.current.open) dialogRef.current.showModal();
  }, []);

  async function run(action: (id: string) => Promise<PaymentRequest>) {
    setError("");
    setIsSaving(true);
    try {
      const updated = await action(current.id);
      setCurrent(updated);
      setComment("");
      onSaved(RESULT_MESSAGES[updated.status]);
    } catch (requestError) {
      setError(requestError instanceof Error ? requestError.message : "No se pudo completar la operación.");
      // The request may have changed: approving evaluates it again and can leave it blocked.
      const refreshed = await getPaymentRequest(current.id).catch(() => null);
      if (refreshed && refreshed.status !== current.status) {
        setCurrent(refreshed);
        onSaved(RESULT_MESSAGES[refreshed.status]);
      }
    } finally {
      setIsSaving(false);
    }
  }

  return <dialog ref={dialogRef} className="supplier-dialog" aria-labelledby="payment-dialog-title" onClose={onClose}>
    <h2 id="payment-dialog-title">Factura {current.invoice_number}</h2>
    <dl className="request-details">
      <dt>Estado</dt><dd>{STATUS_LABELS[current.status]}</dd>
      <dt>Proveedor</dt><dd>{current.supplier_name}</dd>
      <dt>Importe</dt><dd>{formatAmount(current.amount)}</dd>
      <dt>IBAN</dt><dd>{current.beneficiary_iban_masked}</dd>
      <dt>Fecha</dt><dd>{formatDate(current.invoice_date)}</dd>
      <dt>Vencimiento</dt><dd>{current.due_date ? formatDate(current.due_date) : "Sin indicar"}</dd>
      <dt>Creada por</dt><dd>{current.created_by_name}</dd>
      {current.description && <><dt>Descripción</dt><dd>{current.description}</dd></>}
    </dl>

    {latest && <section aria-label="Evaluación de riesgo">
      <p className="dialog-note">Evaluada el {new Date(latest.created_at).toLocaleString("es-ES")} · Aprobaciones necesarias: {latest.required_approvals}{previous.length > 0 && ` · Evaluaciones anteriores: ${previous.length}`}</p>
      {latest.findings.length === 0 && <p className="dialog-note">Ninguna regla ha detectado problemas.</p>}
      <ul className="request-findings">{latest.findings.map((finding) => <li key={finding.code} className={finding.severity === "BLOCKING" ? "blocking" : undefined}><strong>{finding.rule}</strong> · {finding.description}</li>)}</ul>
    </section>}
    {current.decisions.length > 0 && <ul className="account-history" aria-label="Decisiones">{current.decisions.map((item) => <li key={item.approver_id}>
      <strong>{item.decision === "APPROVED" ? "Aprobada" : "Rechazada"} por {item.approver_name}</strong>
      <small>{new Date(item.decided_at).toLocaleString("es-ES")}</small>
      {item.reason && <span>{item.reason}</span>}
    </li>)}</ul>}
    {canReject && <label>{isPending ? "Comentario (obligatorio para rechazar)" : "Motivo del rechazo"}<textarea rows={3} maxLength={1000} value={comment} onChange={(event) => setComment(event.target.value)} /></label>}
    {current.status === "DRAFT" && <p className="dialog-note">Al enviarla se evaluará su riesgo y ya no podrá modificarse.</p>}

    {error && <p className="error-message" role="alert">{error}</p>}
    <div className="dialog-actions">
      <button type="button" className="secondary-button" onClick={onClose}>Cerrar</button>
      {current.status === "DRAFT" && canManage && isCreator && <>
        <button type="button" className="secondary-button" disabled={isSaving} onClick={onEdit}>Editar</button>
        <button type="button" className="primary-button" disabled={isSaving} onClick={() => run(submitPaymentRequest)}>Enviar</button>
      </>}
      {current.status === "BLOCKED" && canManage && <button type="button" className="primary-button" disabled={isSaving} onClick={() => run(reassessPaymentRequest)}>Reevaluar</button>}
      {canReject && <button type="button" className="secondary-button" disabled={isSaving || !comment.trim()} onClick={() => run((id) => rejectPaymentRequest(id, comment.trim()))}>Rechazar</button>}
      {canDecide && isPending && <button type="button" className="primary-button" disabled={isSaving} onClick={() => run((id) => approvePaymentRequest(id, comment.trim()))}>Aprobar</button>}
    </div>
  </dialog>;
}
