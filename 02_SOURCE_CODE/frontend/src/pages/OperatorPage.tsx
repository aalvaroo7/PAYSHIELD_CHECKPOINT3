import { Dashboard } from "../features/dashboard/Dashboard";
import { RoleShell, RoleUser } from "./RoleShell";
import "../styles/operator.css";

export function OperatorPage({ user, onLogout }: { user: RoleUser; onLogout: () => void }) {
  return <RoleShell user={user} onLogout={onLogout} className="operator-page" title="Haz que cada pago cuente." subtitle="Prepara solicitudes claras y envíalas a una revisión independiente."><Dashboard cards={["drafts", "pending_approval", "blocked", "approved", "rejected", "pending_bank_accounts"]} /><section className="permission-note"><span>OPERATOR</span><p>Puede gestionar proveedores y sus cuentas, y crear o enviar solicitudes. No puede verificar cuentas ni aprobar solicitudes.</p></section></RoleShell>;
}

