import { Dashboard } from "../features/dashboard/Dashboard";
import { RoleShell, RoleUser } from "./RoleShell";
import "../styles/approver.css";

export function ApproverPage({ user, onLogout }: { user: RoleUser; onLogout: () => void }) {
  return <RoleShell user={user} onLogout={onLogout} className="approver-page" title="Review with perspective." subtitle="Your independent judgement turns signals into responsible decisions."><Dashboard cards={["pending_approval", "pending_bank_accounts", "blocked", "approved", "rejected", "suppliers"]} /><section className="permission-note"><span>APPROVER</span><p>Can verify bank accounts and approve or reject other users' requests. Can never decide on something they registered.</p></section></RoleShell>;
}

