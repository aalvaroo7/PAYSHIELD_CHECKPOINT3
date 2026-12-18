import { useEffect, useRef, useState } from "react";
import type { FormEvent, ReactNode } from "react";
import { createSupplier, updateSupplier, verifyBankAccount } from "./suppliersApi";
import type { Supplier, SupplierUpdate } from "./suppliersApi";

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

/** Creates a supplier, or edits the given one. */
export function SupplierFormDialog({ supplier, onClose, onSaved }: DialogProps & { supplier?: Supplier }) {
  async function handleSubmit(data: FormData) {
    const common = {
      legal_name: text(data, "legal_name"),
      contact_email: text(data, "contact_email") || null,
      bank_account_holder: text(data, "bank_account_holder"),
    };
    const iban = text(data, "bank_iban");
    if (supplier) {
      const changes: SupplierUpdate = { ...common, is_active: data.has("is_active") };
      if (iban) changes.bank_iban = iban;
      await updateSupplier(supplier.id, changes);
      onSaved("Proveedor actualizado.");
    } else {
      await createSupplier({ ...common, supplier_code: text(data, "supplier_code"), bank_iban: iban });
      onSaved("Proveedor registrado. Su cuenta queda pendiente de verificación.");
    }
  }

  return <FormDialog title={supplier ? `Editar ${supplier.supplier_code}` : "Nuevo proveedor"} submitLabel="Guardar" onSubmit={handleSubmit} onClose={onClose}>
    {!supplier && <label>Código interno<input name="supplier_code" maxLength={40} required /></label>}
    <label>Nombre legal<input name="legal_name" defaultValue={supplier?.legal_name} maxLength={180} required /></label>
    <label>Email de contacto (opcional)<input name="contact_email" type="email" defaultValue={supplier?.contact_email ?? ""} maxLength={255} /></label>
    <label>Titular de la cuenta<input name="bank_account_holder" defaultValue={supplier?.bank_account_holder} maxLength={180} required /></label>
    <label>IBAN de referencia<input name="bank_iban" autoComplete="off" maxLength={50} placeholder={supplier ? `Sin cambios: ${supplier.bank_iban_masked}` : "ES00 0000 0000 0000 0000 0000"} required={!supplier} /></label>
    {supplier && <>
      <label className="checkbox-label"><input name="is_active" type="checkbox" defaultChecked={supplier.is_active} /> Proveedor activo</label>
      <p className="dialog-note">Si cambias el titular o el IBAN, la cuenta volverá a quedar pendiente de verificación.</p>
    </>}
  </FormDialog>;
}

export function VerifyAccountDialog({ supplier, onClose, onSaved }: DialogProps & { supplier: Supplier }) {
  async function handleSubmit(data: FormData) {
    await verifyBankAccount(supplier.id, text(data, "note"));
    onSaved(`Cuenta de ${supplier.legal_name} verificada internamente.`);
  }

  return <FormDialog title="Verificar cuenta" submitLabel="Confirmar verificación" onSubmit={handleSubmit} onClose={onClose}>
    <p className="dialog-note">{supplier.legal_name}<br />{supplier.bank_iban_masked}</p>
    <p className="dialog-note">Contacta con el proveedor por un canal que ya conocías, nunca con los datos de la factura o del correo recibido. PayShield registra tu declaración; no consulta al banco.</p>
    <label>¿Qué has comprobado y cómo?<textarea name="note" rows={4} maxLength={1000} required /></label>
  </FormDialog>;
}
