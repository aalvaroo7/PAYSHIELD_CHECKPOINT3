import { useEffect, useRef, useState } from "react";
import type { FormEvent, ReactNode } from "react";

export function FormDialog({ title, submitLabel, children, onSubmit, onClose }: {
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

/** Trimmed value of a form field. */
export function text(data: FormData, field: string): string {
  return String(data.get(field) ?? "").trim();
}
