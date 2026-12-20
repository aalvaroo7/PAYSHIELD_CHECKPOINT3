import { Dashboard } from "../features/dashboard/Dashboard";
import { RoleShell, RoleUser } from "./RoleShell";
import "../styles/approver.css";

export function ApproverPage({ user, onLogout }: { user: RoleUser; onLogout: () => void }) {
  return <RoleShell user={user} onLogout={onLogout} className="approver-page" title="Revisa con perspectiva." subtitle="Tu criterio independiente convierte las señales en decisiones responsables."><Dashboard cards={["pending_approval", "pending_bank_accounts", "blocked", "approved", "rejected", "suppliers"]} /><section className="permission-note"><span>APPROVER</span><p>Puede verificar cuentas bancarias y aprobar o rechazar solicitudes de otros usuarios. Nunca puede decidir sobre lo que ha registrado.</p></section></RoleShell>;
}

