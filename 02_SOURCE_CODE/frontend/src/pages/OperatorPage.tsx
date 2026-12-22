import { Dashboard } from "../features/dashboard/Dashboard";
import { RoleShell, RoleUser } from "./RoleShell";
import "../styles/operator.css";

export function OperatorPage({ user, onLogout }: { user: RoleUser; onLogout: () => void }) {
  return <RoleShell user={user} onLogout={onLogout} className="operator-page" title="Make every payment count." subtitle="Prepare clear requests and send them for independent review."><Dashboard cards={["drafts", "pending_approval", "blocked", "approved", "rejected", "pending_bank_accounts"]} /><section className="permission-note"><span>OPERATOR</span><p>Can manage suppliers and their accounts, and create or submit requests. Cannot verify accounts or approve requests.</p></section></RoleShell>;
}

