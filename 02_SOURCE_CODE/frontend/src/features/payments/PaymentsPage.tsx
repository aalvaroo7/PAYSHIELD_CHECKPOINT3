import { useEffect, useState } from "react";
import { RoleShell } from "../../pages/RoleShell";
import type { RoleUser } from "../../pages/RoleShell";
import { listAllSuppliers } from "../suppliers/suppliersApi";
import type { Supplier } from "../suppliers/suppliersApi";
import { PaymentDetailDialog, PaymentFormDialog } from "./PaymentDialogs";
import { STATUS_LABELS, formatAmount, formatDate, listPaymentRequests } from "./paymentsApi";
import type { PaymentRequest, PaymentStatus } from "./paymentsApi";

const PAGE_SIZE = 20;

const STATUS_CLASSES: Partial<Record<PaymentStatus, string>> = {
  BLOCKED: "blocked",
  REJECTED: "blocked",
  PENDING_APPROVAL: "waiting",
  PENDING_SECOND_APPROVAL: "waiting",
};

type OpenDialog = { type: "create" } | { type: "detail" | "edit"; request: PaymentRequest };

export function PaymentsPage({ user, onLogout }: { user: RoleUser; onLogout: () => void }) {
  const [requests, setRequests] = useState<PaymentRequest[] | null>(null);
  const [total, setTotal] = useState(0);
  const [suppliers, setSuppliers] = useState<Supplier[]>([]);
  const [query, setQuery] = useState({ status: "", supplierId: "", offset: 0, version: 0 });
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [dialog, setDialog] = useState<OpenDialog | null>(null);

  // Only hides unavailable actions: the backend is what enforces these permissions.
  const canManage = user.role === "ADMIN" || user.role === "OPERATOR";

  useEffect(() => {
    listAllSuppliers().then(setSuppliers).catch((requestError: unknown) => {
      setError(requestError instanceof Error ? requestError.message : "Could not load the suppliers.");
    });
  }, []);

  useEffect(() => {
    let isCurrent = true;
    setError("");
    listPaymentRequests({ status: query.status, supplierId: query.supplierId, limit: PAGE_SIZE, offset: query.offset })
      .then((result) => {
        if (!isCurrent) return;
        setRequests(result.items);
        setTotal(result.total);
      })
      .catch((requestError: unknown) => {
        if (isCurrent) setError(requestError instanceof Error ? requestError.message : "Could not load the list.");
      });
    return () => { isCurrent = false; };
  }, [query]);

  function filter(change: { status?: string; supplierId?: string }) {
    setNotice("");
    setQuery((current) => ({ ...current, ...change, offset: 0 }));
  }

  function refresh(message: string) {
    setNotice(message);
    setQuery((current) => ({ ...current, version: current.version + 1 }));
  }

  function handleFormSaved(message: string) {
    setDialog(null);
    refresh(message);
  }

  function goToOffset(offset: number) {
    setQuery((current) => ({ ...current, offset }));
  }

  return <RoleShell user={user} onLogout={onLogout} className="payments-page" title="Requests" subtitle="Every invoice is checked against the supplier's verified account before it can be approved.">
    <div className="suppliers-toolbar">
      <div className="payments-toolbar">
        <label>Status<select value={query.status} onChange={(event) => filter({ status: event.target.value })}>
          <option value="">All</option>
          {Object.entries(STATUS_LABELS).map(([value, label]) => <option key={value} value={value}>{label}</option>)}
        </select></label>
        <label>Supplier<select value={query.supplierId} onChange={(event) => filter({ supplierId: event.target.value })}>
          <option value="">All</option>
          {suppliers.map((supplier) => <option key={supplier.id} value={supplier.id}>{supplier.legal_name}</option>)}
        </select></label>
      </div>
      {canManage && <button className="primary-button" onClick={() => setDialog({ type: "create" })}>New request</button>}
    </div>

    {notice && <p className="notice-message" role="status">{notice}</p>}
    {error && <p className="error-message" role="alert">{error}</p>}
    {!error && requests === null && <p className="suppliers-empty">Loading requests…</p>}
    {requests?.length === 0 && <p className="suppliers-empty">{query.status || query.supplierId ? "No request matches the filters." : "No requests yet."}</p>}

    {requests !== null && requests.length > 0 && <div className="suppliers-table-wrapper">
      <table className="suppliers-table">
        <thead><tr><th>Invoice</th><th>Supplier</th><th>Amount</th><th>Due date</th><th>Status</th><th>Actions</th></tr></thead>
        <tbody>{requests.map((request) => <tr key={request.id}>
          <td>{request.invoice_number}<small>{request.created_by_name}</small></td>
          <td>{request.supplier_name}<small className="iban">{request.beneficiary_iban_masked}</small></td>
          <td className="amount">{formatAmount(request.amount)}</td>
          <td>{request.due_date ? formatDate(request.due_date) : "—"}</td>
          <td><span className={`account-status ${STATUS_CLASSES[request.status] ?? ""}`}>{STATUS_LABELS[request.status]}</span></td>
          <td><button className="secondary-button" aria-label={`View invoice ${request.invoice_number} from ${request.supplier_name}`} onClick={() => setDialog({ type: "detail", request })}>View</button></td>
        </tr>)}</tbody>
      </table>
    </div>}

    {total > PAGE_SIZE && <div className="pagination">
      <button className="secondary-button" disabled={query.offset === 0} onClick={() => goToOffset(query.offset - PAGE_SIZE)}>Previous</button>
      <span>{query.offset + 1}–{Math.min(query.offset + PAGE_SIZE, total)} of {total}</span>
      <button className="secondary-button" disabled={query.offset + PAGE_SIZE >= total} onClick={() => goToOffset(query.offset + PAGE_SIZE)}>Next</button>
    </div>}
    <p className="suppliers-footnote">“Approved” is an internal sign-off. PayShield does not execute payments.</p>

    {dialog?.type === "create" && <PaymentFormDialog suppliers={suppliers} onClose={() => setDialog(null)} onSaved={handleFormSaved} />}
    {dialog?.type === "edit" && <PaymentFormDialog request={dialog.request} suppliers={suppliers} onClose={() => setDialog(null)} onSaved={handleFormSaved} />}
    {dialog?.type === "detail" && <PaymentDetailDialog request={dialog.request} user={user} onClose={() => setDialog(null)} onEdit={() => setDialog({ type: "edit", request: dialog.request })} onSaved={refresh} />}
  </RoleShell>;
}
