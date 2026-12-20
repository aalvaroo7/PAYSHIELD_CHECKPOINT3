import { useEffect, useRef, useState } from "react";
import type { FormEvent, ReactNode } from "react";
import { createSupplier, listBankAccounts, registerBankAccount, updateSupplier, verifyBankAccount } from "./suppliersApi";
import type { AccountStatus, BankAccount, Supplier, Verification, VerificationMethod } from "./suppliersApi";

const STATUS_LABELS: Record<AccountStatus, string> = {
  PENDING_VERIFICATION: "Pendiente de verificación",
  VERIFIED: "Activa y verificada",
  REJECTED: "Rechazada",
  SUPERSEDED: "Sustituida",
};

const METHOD_LABELS: Record<VerificationMethod, string> = {
  KNOWN_CONTACT_CHANNEL: "Otro canal de contacto ya conocido",
  PHONE_CALL: "Llamada a un teléfono ya conocido",
  IN_PERSON: "En persona",
};

type DialogProps = { onClose: () => void; onSaved: (message: string) => void };

function FormDialog({ title, submitLabel, children, onSubmit, onClose }: {
  title: string;
  submitLabel: string;
  children: ReactNode;
  onSubmit: (data: FormData) => Promise<void>;
  onClose: () => void;
}) {
  const dialogRef = useRef<HTMLDialogElement>(null);
  const [error, setError] = useState("");
  const [isSaving, setIsSaving] = useState(false);

  useEffect(() => {
    if (dialogRef.current && !dialogRef.current.open) dialogRef.current.showModal();
  }, []);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const data = new FormData(event.currentTarget);
    setError("");
    setIsSaving(true);
    try {
      await onSubmit(data);
    } catch (requestError) {
      setError(requestError instanceof Error ? requestError.message : "No se pudo guardar.");
      setIsSaving(false);
    }
  }

  return <dialog ref={dialogRef} className="supplier-dialog" aria-labelledby="supplier-dialog-title" onClose={onClose}>
    <form onSubmit={handleSubmit}>
      <h2 id="supplier-dialog-title">{title}</h2>
      {children}
      {error && <p className="error-message" role="alert">{error}</p>}
      <div className="dialog-actions">
        <button type="button" className="secondary-button" onClick={onClose}>Cancelar</button>
        <button className="primary-button" disabled={isSaving}>{isSaving ? "Guardando…" : submitLabel}</button>
      </div>
    </form>
  </dialog>;
}

function text(data: FormData, field: string): string {
  return String(data.get(field) ?? "").trim();
}

function AccountFields() {
  return <>
    <label>Titular de la cuenta<input name="account_holder" maxLength={180} required /></label>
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
      onSaved("Proveedor actualizado.");
    } else {
      await createSupplier({ ...details, supplier_code: text(data, "supplier_code"), bank_account: readAccount(data) });
      onSaved("Proveedor registrado. Su cuenta queda pendiente de verificación.");
    }
  }

  return <FormDialog title={supplier ? `Editar ${supplier.supplier_code}` : "Nuevo proveedor"} submitLabel="Guardar" onSubmit={handleSubmit} onClose={onClose}>
    {!supplier && <label>Código interno<input name="supplier_code" maxLength={40} required /></label>}
    <label>Nombre legal<input name="legal_name" defaultValue={supplier?.legal_name} maxLength={180} required /></label>
    <label>NIF/CIF (opcional)<input name="tax_id" defaultValue={supplier?.tax_id ?? ""} maxLength={40} /></label>
    <label>Email de contacto (opcional)<input name="contact_email" type="email" defaultValue={supplier?.contact_email ?? ""} maxLength={255} /></label>
    <label>Teléfono de contacto (opcional)<input name="contact_phone" type="tel" defaultValue={supplier?.contact_phone ?? ""} maxLength={40} /></label>
    {supplier
      ? <label className="checkbox-label"><input name="is_active" type="checkbox" defaultChecked={supplier.is_active} /> Proveedor activo</label>
      : <AccountFields />}
  </FormDialog>;
}

export function ChangeAccountDialog({ supplier, onClose, onSaved }: DialogProps & { supplier: Supplier }) {
  async function handleSubmit(data: FormData) {
    await registerBankAccount(supplier.id, readAccount(data));
    onSaved(`Nueva cuenta de ${supplier.legal_name} pendiente de verificación.`);
  }

  return <FormDialog title={supplier.active_account ? "Cambiar cuenta" : "Registrar cuenta"} submitLabel="Solicitar verificación" onSubmit={handleSubmit} onClose={onClose}>
    <p className="dialog-note">{supplier.legal_name}{supplier.active_account && <><br />La cuenta actual ({supplier.active_account.iban_masked}) seguirá activa hasta que otra persona verifique la nueva.</>}</p>
    <AccountFields />
  </FormDialog>;
}

export function VerifyAccountDialog({ supplier, account, onClose, onSaved }: DialogProps & { supplier: Supplier; account: BankAccount }) {
  async function handleSubmit(data: FormData) {
    const result = text(data, "result") as Verification["result"];
    const verification_method = text(data, "verification_method") as VerificationMethod;
    await verifyBankAccount(supplier.id, account.id, { result, verification_method, note: text(data, "note") });
    onSaved(result === "VERIFIED" ? `Cuenta de ${supplier.legal_name} verificada y activa.` : `Cuenta de ${supplier.legal_name} rechazada.`);
  }

  return <FormDialog title="Verificar cuenta" submitLabel="Registrar resultado" onSubmit={handleSubmit} onClose={onClose}>
    <p className="dialog-note">{supplier.legal_name}<br />{account.account_holder}<br />{account.iban_masked}</p>
    <p className="dialog-note">Contacta con el proveedor por un canal que ya conocías, nunca con los datos de la factura o del correo recibido. PayShield registra tu declaración; no consulta al banco.</p>
    <label>Resultado<select name="result" defaultValue="" required>
      <option value="" disabled>Selecciona…</option>
      <option value="VERIFIED">Los datos son correctos: activar la cuenta</option>
      <option value="REJECTED">No se confirma: rechazar la cuenta</option>
    </select></label>
    <label>Método<select name="verification_method" defaultValue="PHONE_CALL">
      {Object.entries(METHOD_LABELS).map(([value, label]) => <option key={value} value={value}>{label}</option>)}
    </select></label>
    <label>¿Qué has comprobado y cómo?<textarea name="note" rows={4} maxLength={1000} required /></label>
  </FormDialog>;
}

export function AccountHistoryDialog({ supplier, onClose }: { supplier: Supplier; onClose: () => void }) {
  const dialogRef = useRef<HTMLDialogElement>(null);
  const [accounts, setAccounts] = useState<BankAccount[] | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    if (dialogRef.current && !dialogRef.current.open) dialogRef.current.showModal();
    listBankAccounts(supplier.id).then(setAccounts).catch((requestError: unknown) => {
      setError(requestError instanceof Error ? requestError.message : "No se pudo cargar el historial.");
    });
  }, [supplier.id]);

  return <dialog ref={dialogRef} className="supplier-dialog" aria-labelledby="supplier-dialog-title" onClose={onClose}>
    <h2 id="supplier-dialog-title">Cuentas de {supplier.legal_name}</h2>
    {error && <p className="error-message" role="alert">{error}</p>}
    {!error && accounts === null && <p className="dialog-note">Cargando…</p>}
    {accounts?.length === 0 && <p className="dialog-note">Todavía no hay cuentas registradas.</p>}
    <ul className="account-history">{accounts?.map((account) => <li key={account.id}>
      <strong>{STATUS_LABELS[account.status]}</strong>
      <span>{account.account_holder} · {account.iban_masked}</span>
      <small>Registrada: {new Date(account.requested_at).toLocaleString("es-ES")}</small>
      {account.verified_at && <small>Revisada: {new Date(account.verified_at).toLocaleString("es-ES")}{account.verification_method && ` · ${METHOD_LABELS[account.verification_method]}`}</small>}
      {account.verification_note && <small>{account.verification_note}</small>}
    </li>)}</ul>
    <div className="dialog-actions"><button type="button" className="secondary-button" onClick={onClose}>Cerrar</button></div>
  </dialog>;
}
