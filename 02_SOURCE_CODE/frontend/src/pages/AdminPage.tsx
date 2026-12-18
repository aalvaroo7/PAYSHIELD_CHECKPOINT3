import { RoleShell, RoleUser } from "./RoleShell";
import "../styles/admin.css";

export function AdminPage({ user, onLogout }: { user: RoleUser; onLogout: () => void }) {
  return <RoleShell user={user} onLogout={onLogout} className="admin-page" title="Todo bajo control." subtitle="Gestiona tu organización, tus usuarios y el perímetro de proveedores."><section className="role-grid"><article className="role-hero-card"><span className="card-kicker">Resumen de organización</span><strong>4</strong><p>usuarios activos</p><button>Gestionar usuarios ↗</button></article><article className="role-card"><span className="card-kicker">Proveedores</span><strong>12</strong><p>proveedores registrados</p><button>Ver proveedores</button></article><article className="role-card accent-card"><span className="card-kicker">Actividad</span><strong>24</strong><p>acciones esta semana</p><button>Consultar auditoría</button></article></section><section className="permission-note"><span>ADMIN</span><p>Puede gestionar usuarios y proveedores, consultar actividad y revisar solicitudes. La aprobación propia continúa bloqueada por el backend.</p></section></RoleShell>;
}

