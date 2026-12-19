import { useEffect, useState } from "react";
import type { FormEvent } from "react";
import { RoleShell } from "../../pages/RoleShell";
import type { RoleUser } from "../../pages/RoleShell";
import { SupplierFormDialog, VerifyAccountDialog } from "./SupplierDialogs";
import { listSuppliers } from "./suppliersApi";
import type { Supplier } from "./suppliersApi";

const PAGE_SIZE = 20;

type OpenDialog = { type: "create" } | { type: "edit" | "verify"; supplier: Supplier };

export function SuppliersPage({ user, onLogout }: { user: RoleUser; onLogout: () => void }) {
  const [suppliers, setSuppliers] = useState<Supplier[] | null>(null);
  const [total, setTotal] = useState(0);
  const [query, setQuery] = useState({ search: "", offset: 0, version: 0 });
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [dialog, setDialog] = useState<OpenDialog | null>(null);

  // Only hides unavailable actions: the backend is what enforces these permissions.
  const canEdit = user.role === "ADMIN";
  const canVerify = user.role === "ADMIN" || user.role === "APPROVER";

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
        if (isCurrent) setError(requestError instanceof Error ? requestError.message : "No se pudo cargar el listado.");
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

  return <RoleShell user={user} onLogout={onLogout} className="suppliers-page" title="Proveedores" subtitle="Cuentas bancarias de referencia con las que se comparará cada solicitud de pago.">
    <div className="suppliers-toolbar">
      <form role="search" onSubmit={handleSearch}>
        <input name="search" type="search" aria-label="Buscar por nombre o código" placeholder="Nombre o código" maxLength={180} />
        <button className="secondary-button">Buscar</button>
      </form>
      {canEdit && <button className="primary-button" onClick={() => setDialog({ type: "create" })}>Nuevo proveedor</button>}
    </div>

    {notice && <p className="notice-message" role="status">{notice}</p>}
    {error && <p className="error-message" role="alert">{error}</p>}
    {!error && suppliers === null && <p className="suppliers-empty">Cargando proveedores…</p>}
    {suppliers?.length === 0 && <p className="suppliers-empty">{query.search ? "Ningún proveedor coincide con la búsqueda." : "Todavía no hay proveedores registrados."}</p>}

    {suppliers !== null && suppliers.length > 0 && <div className="suppliers-table-wrapper">
      <table className="suppliers-table">
        <thead><tr><th>Código</th><th>Proveedor</th><th>Titular e IBAN</th><th>Cuenta</th>{canVerify && <th>Acciones</th>}</tr></thead>
        <tbody>{suppliers.map((supplier) => <tr key={supplier.id}>
          <td>{supplier.supplier_code}</td>
          <td>{supplier.legal_name}{!supplier.is_active && <span className="inactive-label"> (inactivo)</span>}<small>{supplier.contact_email ?? "Sin email"}</small></td>
          <td>{supplier.bank_account_holder}<small className="iban">{supplier.bank_iban_masked}</small></td>
          <td><span className={`account-status ${supplier.bank_verified ? "verified" : "pending"}`}>{supplier.bank_verified ? "Verificada" : "Pendiente"}</span></td>
          {canVerify && <td><div className="row-actions">
            {canEdit && <button className="secondary-button" aria-label={`Editar ${supplier.legal_name}`} onClick={() => setDialog({ type: "edit", supplier })}>Editar</button>}
            {!supplier.bank_verified && <button className="secondary-button" aria-label={`Verificar cuenta de ${supplier.legal_name}`} onClick={() => setDialog({ type: "verify", supplier })}>Verificar</button>}
          </div></td>}
        </tr>)}</tbody>
      </table>
    </div>}

    {total > PAGE_SIZE && <div className="pagination">
      <button className="secondary-button" disabled={query.offset === 0} onClick={() => goToOffset(query.offset - PAGE_SIZE)}>Anterior</button>
      <span>{query.offset + 1}–{Math.min(query.offset + PAGE_SIZE, total)} de {total}</span>
      <button className="secondary-button" disabled={query.offset + PAGE_SIZE >= total} onClick={() => goToOffset(query.offset + PAGE_SIZE)}>Siguiente</button>
    </div>}
    <p className="suppliers-footnote">«Verificada» es una declaración interna de tu organización, no una confirmación del banco.</p>

    {dialog?.type === "create" && <SupplierFormDialog onClose={() => setDialog(null)} onSaved={handleSaved} />}
    {dialog?.type === "edit" && <SupplierFormDialog supplier={dialog.supplier} onClose={() => setDialog(null)} onSaved={handleSaved} />}
    {dialog?.type === "verify" && <VerifyAccountDialog supplier={dialog.supplier} onClose={() => setDialog(null)} onSaved={handleSaved} />}
  </RoleShell>;
}
