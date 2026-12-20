import type { ReactNode } from "react";
import "../styles/role.css";

export type RoleUser = { id: string; full_name: string; email: string; role: string; organization_id: string };

export function RoleShell({ user, title, subtitle, children, className, onLogout }: { user: RoleUser; title: string; subtitle: string; children: ReactNode; className: string; onLogout: () => void }) {
  const hash = window.location.hash;
  const links = [["#/panel", "Panel"], ["#/proveedores", "Proveedores"], ["#/solicitudes", "Solicitudes"]];
  if (user.role === "ADMIN" || user.role === "AUDITOR") links.push(["#/auditoria", "Auditoría"]);
  if (user.role === "ADMIN") links.push(["#/organizacion", "Organización"]);
  const current = links.some(([href]) => href === hash) ? hash : "#/panel";
  return <div className={`role-page ${className}`}><header className="role-topbar"><a className="brand" href="#/inicio" aria-label="PayShield, página inicial"><span className="brand-symbol">✦</span> payshield</a><nav className="role-nav" aria-label="Principal">{links.map(([href, label]) => <a key={href} href={href} aria-current={href === current ? "page" : undefined}>{label}</a>)}</nav><div className="user-chip"><span>{user.full_name}</span><b>{user.role}</b><button onClick={onLogout} aria-label="Cerrar sesión">Salir ↗</button></div></header><main className="role-main"><p className="section-label">Panel / {user.role}</p><h1>{title}</h1><p className="role-subtitle">{subtitle}</p>{children}</main><footer className="role-footer">PAYSHIELD · {user.email}</footer></div>;
}

