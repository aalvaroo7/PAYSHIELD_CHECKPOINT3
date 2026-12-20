import { useEffect, useState } from "react";
import { listPaymentRequests } from "./paymentsApi";

/** Panel card with the real number of payment requests of the organization. */
export function PaymentsCard() {
  const [total, setTotal] = useState<number | null>(null);

  useEffect(() => {
    listPaymentRequests({ limit: 1 }).then((result) => setTotal(result.total)).catch(() => setTotal(null));
  }, []);

  return <article className="role-hero-card">
    <span className="card-kicker">Solicitudes de pago</span>
    <strong>{total ?? "—"}</strong>
    <p>registradas en tu organización</p>
    <button onClick={() => { window.location.hash = "#/solicitudes"; }}>Gestionar solicitudes</button>
  </article>;
}
