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
  drafts: { kicker: "Drafts", caption: "requests not yet submitted", href: "#/requests", action: "View requests" },
  pending_approval: { kicker: "Pending", caption: "requests awaiting a decision", href: "#/requests", action: "View requests" },
  blocked: { kicker: "Blocked", caption: "because of the supplier's bank account", href: "#/requests", action: "View requests", className: "warning-card" },
  approved: { kicker: "Approved", caption: "internal sign-off completed" },
  rejected: { kicker: "Rejected", caption: "requests turned down with a reason" },
  pending_bank_accounts: { kicker: "Accounts to verify", caption: "new or changed bank details pending", href: "#/suppliers", action: "View suppliers" },
  suppliers: { kicker: "Suppliers", caption: "registered in your organization", href: "#/suppliers", action: "View suppliers" },
  active_users: { kicker: "Users", caption: "active in your organization", href: "#/organization", action: "Manage users" },
  audit_events: { kicker: "Audit", caption: "recorded actions", href: "#/audit", action: "Explore history" },
};

/** Counters of the organization, all of them calculated by the backend. The first one is highlighted. */
export function Dashboard({ cards }: { cards: (keyof Summary)[] }) {
  const [summary, setSummary] = useState<Summary | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    apiRequest<Summary>("/dashboard/summary").then(setSummary).catch((requestError: unknown) => {
      setError(requestError instanceof Error ? requestError.message : "Could not load the summary.");
    });
  }, []);

  return <>
    {error && <p className="error-message" role="alert">{error}</p>}
    <section className="role-grid" aria-label="Summary">{cards.map((name, index) => {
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
