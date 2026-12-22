import { useEffect, useRef, useState } from "react";
import { FormDialog, text } from "../../components/FormDialog";
import { createSupplier, listBankAccounts, registerBankAccount, updateSupplier, verifyBankAccount } from "./suppliersApi";
import type { AccountStatus, BankAccount, Supplier, Verification, VerificationMethod } from "./suppliersApi";

const STATUS_LABELS: Record<AccountStatus, string> = {
  PENDING_VERIFICATION: "Pending verification",
  VERIFIED: "Active and verified",
  REJECTED: "Rejected",
  SUPERSEDED: "Superseded",
};

const METHOD_LABELS: Record<VerificationMethod, string> = {
  KNOWN_CONTACT_CHANNEL: "Another known contact channel",
  PHONE_CALL: "Call to a known phone number",
  IN_PERSON: "In person",
};

type DialogProps = { onClose: () => void; onSaved: (message: string) => void };

function AccountFields() {
  return <>
    <label>Account holder<input name="account_holder" maxLength={180} required /></label>
    <label>IBAN<input name="iban" autoComplete="off" maxLength={50} placeholder="ES00 0000 0000 0000 0000 0000" required /></label>
  </>;
}

function readAccount(data: FormData) {
  return { account_holder: text(data, "account_holder"), iban: text(data, "iban") };
}

/** Creates a supplier with its first account, or edits the details of the given one. */
export function SupplierFormDialog({ supplier, onClose, onSaved }: DialogProps & { supplier?: Supplier }) {
  async function handleSubmit(data: FormData) {
    const details = {
      legal_name: text(data, "legal_name"),
      tax_id: text(data, "tax_id") || null,
      contact_email: text(data, "contact_email") || null,
      contact_phone: text(data, "contact_phone") || null,
    };
    if (supplier) {
      await updateSupplier(supplier.id, { ...details, is_active: data.has("is_active") });
      onSaved("Supplier updated.");
    } else {
      await createSupplier({ ...details, supplier_code: text(data, "supplier_code"), bank_account: readAccount(data) });
      onSaved("Supplier registered. Its account is pending verification.");
    }
  }

  return <FormDialog title={supplier ? `Edit ${supplier.supplier_code}` : "New supplier"} submitLabel="Save" onSubmit={handleSubmit} onClose={onClose}>
    {!supplier && <label>Internal code<input name="supplier_code" maxLength={40} required /></label>}
    <label>Legal name<input name="legal_name" defaultValue={supplier?.legal_name} maxLength={180} required /></label>
    <label>Tax ID (optional)<input name="tax_id" defaultValue={supplier?.tax_id ?? ""} maxLength={40} /></label>
    <label>Contact email (optional)<input name="contact_email" type="email" defaultValue={supplier?.contact_email ?? ""} maxLength={255} /></label>
    <label>Contact phone (optional)<input name="contact_phone" type="tel" defaultValue={supplier?.contact_phone ?? ""} maxLength={40} /></label>
    {supplier
      ? <label className="checkbox-label"><input name="is_active" type="checkbox" defaultChecked={supplier.is_active} /> Active supplier</label>
      : <AccountFields />}
  </FormDialog>;
}

export function ChangeAccountDialog({ supplier, onClose, onSaved }: DialogProps & { supplier: Supplier }) {
  async function handleSubmit(data: FormData) {
    await registerBankAccount(supplier.id, readAccount(data));
    onSaved(`New account for ${supplier.legal_name} pending verification.`);
  }

  return <FormDialog title={supplier.active_account ? "Change account" : "Register account"} submitLabel="Request verification" onSubmit={handleSubmit} onClose={onClose}>
    <p className="dialog-note">{supplier.legal_name}{supplier.active_account && <><br />The current account ({supplier.active_account.iban_masked}) stays active until someone else verifies the new one.</>}</p>
    <AccountFields />
  </FormDialog>;
}

export function VerifyAccountDialog({ supplier, account, onClose, onSaved }: DialogProps & { supplier: Supplier; account: BankAccount }) {
  async function handleSubmit(data: FormData) {
    const result = text(data, "result") as Verification["result"];
    const verification_method = text(data, "verification_method") as VerificationMethod;
    await verifyBankAccount(supplier.id, account.id, { result, verification_method, note: text(data, "note") });
    onSaved(result === "VERIFIED" ? `Account for ${supplier.legal_name} verified and active.` : `Account for ${supplier.legal_name} rejected.`);
  }

  return <FormDialog title="Verify account" submitLabel="Record result" onSubmit={handleSubmit} onClose={onClose}>
    <p className="dialog-note">{supplier.legal_name}<br />{account.account_holder}<br />{account.iban_masked}</p>
    <p className="dialog-note">Contact the supplier through a channel you already knew, never with the details on the invoice or in the email received. PayShield records your statement; it does not check with the bank.</p>
    <label>Result<select name="result" defaultValue="" required>
      <option value="" disabled>Select…</option>
      <option value="VERIFIED">The details are correct: activate the account</option>
      <option value="REJECTED">Not confirmed: reject the account</option>
    </select></label>
    <label>Method<select name="verification_method" defaultValue="PHONE_CALL">
      {Object.entries(METHOD_LABELS).map(([value, label]) => <option key={value} value={value}>{label}</option>)}
    </select></label>
    <label>What did you check, and how?<textarea name="note" rows={4} maxLength={1000} required /></label>
  </FormDialog>;
}

export function AccountHistoryDialog({ supplier, onClose }: { supplier: Supplier; onClose: () => void }) {
  const dialogRef = useRef<HTMLDialogElement>(null);
  const [accounts, setAccounts] = useState<BankAccount[] | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    if (dialogRef.current && !dialogRef.current.open) dialogRef.current.showModal();
    listBankAccounts(supplier.id).then(setAccounts).catch((requestError: unknown) => {
      setError(requestError instanceof Error ? requestError.message : "Could not load the history.");
    });
  }, [supplier.id]);

  return <dialog ref={dialogRef} className="supplier-dialog" aria-labelledby="supplier-dialog-title" onClose={onClose}>
    <h2 id="supplier-dialog-title">Accounts of {supplier.legal_name}</h2>
    {error && <p className="error-message" role="alert">{error}</p>}
    {!error && accounts === null && <p className="dialog-note">Loading…</p>}
    {accounts?.length === 0 && <p className="dialog-note">No accounts registered yet.</p>}
    <ul className="account-history">{accounts?.map((account) => <li key={account.id}>
      <strong>{STATUS_LABELS[account.status]}</strong>
      <span>{account.account_holder} · {account.iban_masked}</span>
      <small>Registered: {new Date(account.requested_at).toLocaleString("en-GB")}</small>
      {account.verified_at && <small>Reviewed: {new Date(account.verified_at).toLocaleString("en-GB")}{account.verification_method && ` · ${METHOD_LABELS[account.verification_method]}`}</small>}
      {account.verification_note && <small>{account.verification_note}</small>}
    </li>)}</ul>
    <div className="dialog-actions"><button type="button" className="secondary-button" onClick={onClose}>Close</button></div>
  </dialog>;
}
