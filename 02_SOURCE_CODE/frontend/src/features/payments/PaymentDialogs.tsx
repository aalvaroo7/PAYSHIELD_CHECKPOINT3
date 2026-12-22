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
  DRAFT: "The request is still a draft.",
  BLOCKED: "The request is blocked. Check the reasons.",
  PENDING_APPROVAL: "The request is pending approval.",
  PENDING_SECOND_APPROVAL: "The request needs approval from another person.",
  APPROVED: "Request approved.",
  REJECTED: "Request rejected.",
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
      onSaved("Draft updated.");
    } else {
      await createPaymentRequest({ ...details, currency: "EUR", beneficiary_iban: iban });
      onSaved("Draft saved. Open it to review and submit it.");
    }
  }

  return <FormDialog title={request ? "Edit draft" : "New request"} submitLabel="Save draft" onSubmit={handleSubmit} onClose={onClose}>
    <label>Supplier<select name="supplier_id" defaultValue={request?.supplier_id ?? ""} required>
      <option value="" disabled>Select…</option>
      {suppliers.filter((supplier) => supplier.is_active || supplier.id === request?.supplier_id).map((supplier) => <option key={supplier.id} value={supplier.id}>{supplier.supplier_code} · {supplier.legal_name}</option>)}
    </select></label>
    <label>Invoice number<input name="invoice_number" defaultValue={request?.invoice_number} maxLength={80} required /></label>
    <label>Amount (EUR)<input name="amount" type="number" min="0.01" step="0.01" defaultValue={request?.amount} required /></label>
    <label>Invoice date<input name="invoice_date" type="date" defaultValue={request?.invoice_date} required /></label>
    <label>Due date (optional)<input name="due_date" type="date" defaultValue={request?.due_date ?? ""} /></label>
    <label>IBAN shown on the invoice<input name="beneficiary_iban" autoComplete="off" maxLength={50} placeholder={request ? `Unchanged: ${request.beneficiary_iban_masked}` : "ES00 0000 0000 0000 0000 0000"} required={!request} /></label>
    <label>Description (optional)<textarea name="description" rows={3} defaultValue={request?.description ?? ""} maxLength={1000} /></label>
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
      setError(requestError instanceof Error ? requestError.message : "The operation could not be completed.");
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
    <h2 id="payment-dialog-title">Invoice {current.invoice_number}</h2>
    <dl className="request-details">
      <dt>Status</dt><dd>{STATUS_LABELS[current.status]}</dd>
      <dt>Supplier</dt><dd>{current.supplier_name}</dd>
      <dt>Amount</dt><dd>{formatAmount(current.amount)}</dd>
      <dt>IBAN</dt><dd>{current.beneficiary_iban_masked}</dd>
      <dt>Date</dt><dd>{formatDate(current.invoice_date)}</dd>
      <dt>Due date</dt><dd>{current.due_date ? formatDate(current.due_date) : "Not specified"}</dd>
      <dt>Created by</dt><dd>{current.created_by_name}</dd>
      {current.description && <><dt>Description</dt><dd>{current.description}</dd></>}
    </dl>

    {latest && <section aria-label="Risk assessment">
      <p className="dialog-note">Assessed on {new Date(latest.created_at).toLocaleString("en-GB")} · Approvals required: {latest.required_approvals}{previous.length > 0 && ` · Previous assessments: ${previous.length}`}</p>
      {latest.findings.length === 0 && <p className="dialog-note">No rule has found any issues.</p>}
      <ul className="request-findings">{latest.findings.map((finding) => <li key={finding.code} className={finding.severity === "BLOCKING" ? "blocking" : undefined}><strong>{finding.rule}</strong> · {finding.description}</li>)}</ul>
    </section>}
    {current.decisions.length > 0 && <ul className="account-history" aria-label="Decisions">{current.decisions.map((item) => <li key={item.approver_id}>
      <strong>{item.decision === "APPROVED" ? "Approved" : "Rejected"} by {item.approver_name}</strong>
      <small>{new Date(item.decided_at).toLocaleString("en-GB")}</small>
      {item.reason && <span>{item.reason}</span>}
    </li>)}</ul>}
    {canReject && <label>{isPending ? "Comment (required to reject)" : "Reason for rejection"}<textarea rows={3} maxLength={1000} value={comment} onChange={(event) => setComment(event.target.value)} /></label>}
    {current.status === "DRAFT" && <p className="dialog-note">When it is submitted, its risk is assessed and it can no longer be changed.</p>}

    {error && <p className="error-message" role="alert">{error}</p>}
    <div className="dialog-actions">
      <button type="button" className="secondary-button" onClick={onClose}>Close</button>
      {current.status === "DRAFT" && canManage && isCreator && <>
        <button type="button" className="secondary-button" disabled={isSaving} onClick={onEdit}>Edit</button>
        <button type="button" className="primary-button" disabled={isSaving} onClick={() => run(submitPaymentRequest)}>Submit</button>
      </>}
      {current.status === "BLOCKED" && canManage && <button type="button" className="primary-button" disabled={isSaving} onClick={() => run(reassessPaymentRequest)}>Reassess</button>}
      {canReject && <button type="button" className="secondary-button" disabled={isSaving || !comment.trim()} onClick={() => run((id) => rejectPaymentRequest(id, comment.trim()))}>Reject</button>}
      {canDecide && isPending && <button type="button" className="primary-button" disabled={isSaving} onClick={() => run((id) => approvePaymentRequest(id, comment.trim()))}>Approve</button>}
    </div>
  </dialog>;
}
