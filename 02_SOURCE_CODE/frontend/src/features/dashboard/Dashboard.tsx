import { useEffect, useState } from "react";
import { apiRequest } from "../../lib/api";

type Summary = {
  drafts: number;
  pending_approval: number;
  blocked: number;
  approved: number;
  rejected: number;
  pending_bank_accounts: number;
  suppliers: number;
  active_users: number;
  audit_events: number;
};

type Card = { kicker: string; caption: string; href?: string; action?: string; className?: string };

const CARDS: Record<keyof Summary, Card> = {
  drafts: { kicker: "Borradores", caption: "solicitudes sin enviar", href: "#/solicitudes", action: "Ver solicitudes" },
  pending_approval: { kicker: "Pendientes", caption: "solicitudes esperando una decisión", href: "#/solicitudes", action: "Ver solicitudes" },
  blocked: { kicker: "Bloqueadas", caption: "por la cuenta bancaria del proveedor", href: "#/solicitudes", action: "Ver solicitudes", className: "warning-card" },
  approved: { kicker: "Aprobadas", caption: "visto bueno interno completado" },
  rejected: { kicker: "Rechazadas", caption: "solicitudes descartadas con motivo" },
  pending_bank_accounts: { kicker: "Cuentas por verificar", caption: "altas o cambios bancarios pendientes", href: "#/proveedores", action: "Ver proveedores" },
  suppliers: { kicker: "Proveedores", caption: "registrados en tu organización", href: "#/proveedores", action: "Ver proveedores" },
  active_users: { kicker: "Usuarios", caption: "activos en tu organización", href: "#/organizacion", action: "Gestionar usuarios" },
  audit_events: { kicker: "Auditoría", caption: "acciones registradas", href: "#/auditoria", action: "Explorar historial" },
};

/** Counters of the organization, all of them calculated by the backend. The first one is highlighted. */
export function Dashboard({ cards }: { cards: (keyof Summary)[] }) {
  const [summary, setSummary] = useState<Summary | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    apiRequest<Summary>("/dashboard/summary").then(setSummary).catch((requestError: unknown) => {
      setError(requestError instanceof Error ? requestError.message : "No se pudo cargar el resumen.");
    });
  }, []);

  return <>
    {error && <p className="error-message" role="alert">{error}</p>}
    <section className="role-grid" aria-label="Resumen">{cards.map((name, index) => {
      const card = CARDS[name];
      return <article key={name} className={`${index === 0 ? "role-hero-card" : "role-card"} ${card.className ?? ""}`}>
        <span className="card-kicker">{card.kicker}</span>
        <strong>{summary ? summary[name] : "—"}</strong>
        <p>{card.caption}</p>
        {card.href && <button onClick={() => { window.location.hash = card.href!; }}>{card.action}</button>}
      </article>;
    })}</section>
  </>;
}
