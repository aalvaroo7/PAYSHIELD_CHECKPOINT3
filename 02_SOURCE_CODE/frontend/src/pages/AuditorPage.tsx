import { Dashboard } from "../features/dashboard/Dashboard";
import { RoleShell, RoleUser } from "./RoleShell";
import "../styles/auditor.css";

export function AuditorPage({ user, onLogout }: { user: RoleUser; onLogout: () => void }) {
  return <RoleShell user={user} onLogout={onLogout} className="auditor-page" title="See the full trail." subtitle="Every action leaves a trace. Your job is to be able to reconstruct it."><Dashboard cards={["audit_events", "pending_approval", "blocked", "approved", "rejected", "pending_bank_accounts"]} /><section className="permission-note"><span>AUDITOR</span><p>Can view data, requests and history. Cannot create, change, approve or verify information.</p></section></RoleShell>;
}

