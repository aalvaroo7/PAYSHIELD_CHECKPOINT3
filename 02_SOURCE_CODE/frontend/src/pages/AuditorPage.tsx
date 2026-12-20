import { Dashboard } from "../features/dashboard/Dashboard";
import { RoleShell, RoleUser } from "./RoleShell";
import "../styles/auditor.css";

export function AuditorPage({ user, onLogout }: { user: RoleUser; onLogout: () => void }) {
  return <RoleShell user={user} onLogout={onLogout} className="auditor-page" title="Mira el recorrido completo." subtitle="Toda acción deja una señal. Tu trabajo es poder reconstruirla."><Dashboard cards={["audit_events", "pending_approval", "blocked", "approved", "rejected", "pending_bank_accounts"]} /><section className="permission-note"><span>AUDITOR</span><p>Puede consultar datos, solicitudes e historial. No puede crear, modificar, aprobar ni verificar información.</p></section></RoleShell>;
}

