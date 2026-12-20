import { Dashboard } from "../features/dashboard/Dashboard";
import { RoleShell, RoleUser } from "./RoleShell";
import "../styles/admin.css";

export function AdminPage({ user, onLogout }: { user: RoleUser; onLogout: () => void }) {
  return <RoleShell user={user} onLogout={onLogout} className="admin-page" title="Todo bajo control." subtitle="Gestiona tu organización, tus usuarios y el perímetro de proveedores."><Dashboard cards={["pending_approval", "blocked", "pending_bank_accounts", "drafts", "approved", "rejected", "suppliers", "active_users", "audit_events"]} /><section className="permission-note"><span>ADMIN</span><p>Puede gestionar usuarios y proveedores, y consultar solicitudes y actividad. No verifica cuentas ni aprueba solicitudes.</p></section></RoleShell>;
}

