import { RoleShell, RoleUser } from "./RoleShell";
import "../styles/approver.css";

export function ApproverPage({ user, onLogout }: { user: RoleUser; onLogout: () => void }) {
  return <RoleShell user={user} onLogout={onLogout} className="approver-page" title="Revisa con perspectiva." subtitle="Tu criterio independiente convierte las señales en decisiones responsables."><section className="role-grid"><article className="role-hero-card"><span className="card-kicker">Pendientes de revisión</span><strong>06</strong><p>solicitudes esperando una decisión</p><button>Empezar revisión ↗</button></article><article className="role-card warning-card"><span className="card-kicker">Riesgo alto</span><strong>02</strong><p>requieren verificación independiente</p><button>Ver alertas</button></article><article className="role-card"><span className="card-kicker">Resueltas hoy</span><strong>14</strong><p>decisiones trazables</p></article></section><section className="permission-note"><span>APPROVER</span><p>Puede verificar cuentas bancarias y aprobar o rechazar solicitudes de otros usuarios. Nunca puede decidir sobre lo que ha registrado.</p></section></RoleShell>;
}

