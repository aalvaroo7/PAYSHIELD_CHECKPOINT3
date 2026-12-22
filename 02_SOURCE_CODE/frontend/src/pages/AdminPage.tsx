import { Dashboard } from "../features/dashboard/Dashboard";
import { RoleShell, RoleUser } from "./RoleShell";
import "../styles/admin.css";

export function AdminPage({ user, onLogout }: { user: RoleUser; onLogout: () => void }) {
  return <RoleShell user={user} onLogout={onLogout} className="admin-page" title="Everything under control." subtitle="Manage your organization, your users and your supplier base."><Dashboard cards={["pending_approval", "blocked", "pending_bank_accounts", "drafts", "approved", "rejected", "suppliers", "active_users", "audit_events"]} /><section className="permission-note"><span>ADMIN</span><p>Can manage users and suppliers, and view requests and activity. Does not verify accounts or approve requests.</p></section></RoleShell>;
}

