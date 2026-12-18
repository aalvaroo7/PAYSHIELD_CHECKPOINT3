import type { ReactNode } from "react";
import "../styles/role.css";

export type RoleUser = { full_name: string; email: string; role: string; organization_id: string };

export function RoleShell({ user, title, subtitle, children, className, onLogout }: { user: RoleUser; title: string; subtitle: string; children: ReactNode; className: string; onLogout: () => void }) {
  return <div className={`role-page ${className}`}><header className="role-topbar"><a className="brand" href="/"><span className="brand-symbol">✦</span> payshield</a><div className="user-chip"><span>{user.full_name}</span><b>{user.role}</b><button onClick={onLogout} aria-label="Cerrar sesión">Salir ↗</button></div></header><main className="role-main"><p className="section-label">Panel / {user.role}</p><h1>{title}</h1><p className="role-subtitle">{subtitle}</p>{children}</main><footer className="role-footer">PAYSHIELD · {user.email}</footer></div>;
}

