import { useEffect, useState } from "react";
import { listSuppliers } from "./suppliersApi";

/** Panel card with the real number of suppliers of the organization. */
export function SupplierCard({ caption, action }: { caption: string; action: string }) {
  const [total, setTotal] = useState<number | null>(null);

  useEffect(() => {
    listSuppliers({ limit: 1 }).then((result) => setTotal(result.total)).catch(() => setTotal(null));
  }, []);

  return <article className="role-card">
    <span className="card-kicker">Proveedores</span>
    <strong>{total ?? "—"}</strong>
    <p>{caption}</p>
    <button onClick={() => { window.location.hash = "#/proveedores"; }}>{action}</button>
  </article>;
}
