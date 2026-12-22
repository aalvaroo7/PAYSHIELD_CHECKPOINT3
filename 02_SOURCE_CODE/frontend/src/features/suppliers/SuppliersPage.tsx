import { useEffect, useState } from "react";
import type { FormEvent } from "react";
import { RoleShell } from "../../pages/RoleShell";
import type { RoleUser } from "../../pages/RoleShell";
import { AccountHistoryDialog, ChangeAccountDialog, SupplierFormDialog, VerifyAccountDialog } from "./SupplierDialogs";
import { listSuppliers } from "./suppliersApi";
import type { BankAccount, Supplier } from "./suppliersApi";

const PAGE_SIZE = 20;

type OpenDialog =
  | { type: "create" }
  | { type: "edit" | "account" | "history"; supplier: Supplier }
  | { type: "verify"; supplier: Supplier; account: BankAccount };

function AccountSummary({ account }: { account: BankAccount }) {
  return <>{account.account_holder}<small className="iban">{account.iban_masked}</small></>;
}

export function SuppliersPage({ user, onLogout }: { user: RoleUser; onLogout: () => void }) {
  const [suppliers, setSuppliers] = useState<Supplier[] | null>(null);
  const [total, setTotal] = useState(0);
  const [query, setQuery] = useState({ search: "", offset: 0, version: 0 });
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [dialog, setDialog] = useState<OpenDialog | null>(null);

  // Only hides unavailable actions: the backend is what enforces these permissions.
  const canEdit = user.role === "ADMIN" || user.role === "OPERATOR";
  const canVerify = user.role === "APPROVER";

  useEffect(() => {
    let isCurrent = true;
    setError("");
    listSuppliers({ search: query.search, limit: PAGE_SIZE, offset: query.offset })
      .then((result) => {
        if (!isCurrent) return;
        setSuppliers(result.items);
        setTotal(result.total);
      })
      .catch((requestError: unknown) => {
        if (isCurrent) setError(requestError instanceof Error ? requestError.message : "Could not load the list.");
      });
    return () => { isCurrent = false; };
  }, [query]);

  function handleSearch(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const search = String(new FormData(event.currentTarget).get("search") ?? "").trim();
    setNotice("");
    setQuery((current) => ({ ...current, search, offset: 0 }));
  }

  function handleSaved(message: string) {
    setDialog(null);
    setNotice(message);
    setQuery((current) => ({ ...current, version: current.version + 1 }));
  }

  function goToOffset(offset: number) {
    setQuery((current) => ({ ...current, offset }));
  }

  return <RoleShell user={user} onLogout={onLogout} className="suppliers-page" title="Suppliers" subtitle="Reference bank accounts that every payment request will be compared against.">
    <div className="suppliers-toolbar">
      <form role="search" onSubmit={handleSearch}>
        <input name="search" type="search" aria-label="Search by name or code" placeholder="Name or code" maxLength={180} />
        <button className="secondary-button">Search</button>
      </form>
      {canEdit && <button className="primary-button" onClick={() => setDialog({ type: "create" })}>New supplier</button>}
    </div>

    {notice && <p className="notice-message" role="status">{notice}</p>}
    {error && <p className="error-message" role="alert">{error}</p>}
    {!error && suppliers === null && <p className="suppliers-empty">Loading suppliers…</p>}
    {suppliers?.length === 0 && <p className="suppliers-empty">{query.search ? "No supplier matches the search." : "No suppliers registered yet."}</p>}

    {suppliers !== null && suppliers.length > 0 && <div className="suppliers-table-wrapper">
      <table className="suppliers-table">
        <thead><tr><th>Code</th><th>Supplier</th><th>Active account</th><th>Pending verification</th><th>Actions</th></tr></thead>
        <tbody>{suppliers.map((supplier) => {
          const { active_account: active, pending_account: pending } = supplier;
          return <tr key={supplier.id}>
            <td>{supplier.supplier_code}</td>
            <td>{supplier.legal_name}{!supplier.is_active && <span className="inactive-label"> (inactive)</span>}<small>{supplier.contact_email ?? "No email"}</small></td>
            <td>{active ? <AccountSummary account={active} /> : <span className="account-status pending">No active account</span>}</td>
            <td>{pending ? <AccountSummary account={pending} /> : "—"}</td>
            <td><div className="row-actions">
              {canEdit && <button className="secondary-button" aria-label={`Edit ${supplier.legal_name}`} onClick={() => setDialog({ type: "edit", supplier })}>Edit</button>}
              {canEdit && !pending && <button className="secondary-button" aria-label={`${active ? "Change" : "Register"} account of ${supplier.legal_name}`} onClick={() => setDialog({ type: "account", supplier })}>{active ? "Change account" : "Register account"}</button>}
              {canVerify && pending && pending.requested_by !== user.id && <button className="secondary-button" aria-label={`Verify account of ${supplier.legal_name}`} onClick={() => setDialog({ type: "verify", supplier, account: pending })}>Verify</button>}
              <button className="secondary-button" aria-label={`Account history of ${supplier.legal_name}`} onClick={() => setDialog({ type: "history", supplier })}>History</button>
            </div></td>
          </tr>;
        })}</tbody>
      </table>
    </div>}

    {total > PAGE_SIZE && <div className="pagination">
      <button className="secondary-button" disabled={query.offset === 0} onClick={() => goToOffset(query.offset - PAGE_SIZE)}>Previous</button>
      <span>{query.offset + 1}–{Math.min(query.offset + PAGE_SIZE, total)} of {total}</span>
      <button className="secondary-button" disabled={query.offset + PAGE_SIZE >= total} onClick={() => goToOffset(query.offset + PAGE_SIZE)}>Next</button>
    </div>}
    <p className="suppliers-footnote">Verifying an account is an internal statement by your organization, not a confirmation from the bank.</p>

    {dialog?.type === "create" && <SupplierFormDialog onClose={() => setDialog(null)} onSaved={handleSaved} />}
    {dialog?.type === "edit" && <SupplierFormDialog supplier={dialog.supplier} onClose={() => setDialog(null)} onSaved={handleSaved} />}
    {dialog?.type === "account" && <ChangeAccountDialog supplier={dialog.supplier} onClose={() => setDialog(null)} onSaved={handleSaved} />}
    {dialog?.type === "history" && <AccountHistoryDialog supplier={dialog.supplier} onClose={() => setDialog(null)} />}
    {dialog?.type === "verify" && <VerifyAccountDialog supplier={dialog.supplier} account={dialog.account} onClose={() => setDialog(null)} onSaved={handleSaved} />}
  </RoleShell>;
}
