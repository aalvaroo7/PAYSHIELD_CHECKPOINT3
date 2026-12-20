import { useEffect, useState } from "react";
import { listPaymentRequests } from "./paymentsApi";
import type { PaymentStatus } from "./paymentsApi";

/** Panel card with the real number of payment requests in the given statuses, or of all of them. */
export function PaymentsCard({ kicker, caption, action, className = "role-card", statuses }: {
  kicker: string;
  caption: string;
  action?: string;
  className?: string;
  statuses?: PaymentStatus[];
}) {
  const [total, setTotal] = useState<number | null>(null);
  const filter = statuses?.join(",") ?? "";

  useEffect(() => {
    Promise.all(filter.split(",").map((status) => listPaymentRequests({ status, limit: 1 })))
      .then((results) => setTotal(results.reduce((sum, result) => sum + result.total, 0)))
      .catch(() => setTotal(null));
  }, [filter]);

  return <article className={className}>
    <span className="card-kicker">{kicker}</span>
    <strong>{total ?? "—"}</strong>
    <p>{caption}</p>
    {action && <button onClick={() => { window.location.hash = "#/solicitudes"; }}>{action}</button>}
  </article>;
}
