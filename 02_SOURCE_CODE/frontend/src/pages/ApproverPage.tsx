import { PaymentsCard } from "../features/payments/PaymentsCard";
import { RoleShell, RoleUser } from "./RoleShell";
import "../styles/approver.css";

export function ApproverPage({ user, onLogout }: { user: RoleUser; onLogout: () => void }) {
  return <RoleShell user={user} onLogout={onLogout} className="approver-page" title="Revisa con perspectiva." subtitle="Tu criterio independiente convierte las señales en decisiones responsables."><section className="role-grid"><PaymentsCard className="role-hero-card" kicker="Pendientes de revisión" caption="solicitudes esperando una decisión" action="Empezar revisión" statuses={["PENDING_APPROVAL", "PENDING_SECOND_APPROVAL"]} /><PaymentsCard className="role-card warning-card" kicker="Bloqueadas" caption="por la cuenta bancaria del proveedor" action="Ver solicitudes" statuses={["BLOCKED"]} /><PaymentsCard kicker="Resueltas" caption="aprobadas o rechazadas" statuses={["APPROVED", "REJECTED"]} /></section><section className="permission-note"><span>APPROVER</span><p>Puede verificar cuentas bancarias y aprobar o rechazar solicitudes de otros usuarios. Nunca puede decidir sobre lo que ha registrado.</p></section></RoleShell>;
}

