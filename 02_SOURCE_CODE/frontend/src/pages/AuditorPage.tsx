import { RoleShell, RoleUser } from "./RoleShell";
import "../styles/auditor.css";

export function AuditorPage({ user, onLogout }: { user: RoleUser; onLogout: () => void }) {
  return <RoleShell user={user} onLogout={onLogout} className="auditor-page" title="Mira el recorrido completo." subtitle="Toda acción deja una señal. Tu trabajo es poder reconstruirla."><section className="role-grid"><article className="role-hero-card"><span className="card-kicker">Eventos auditables</span><strong>128</strong><p>acciones registradas</p><button>Explorar historial ↗</button></article><article className="role-card"><span className="card-kicker">Organización</span><strong>100%</strong><p>datos aislados y trazables</p></article><article className="role-card dark-card"><span className="card-kicker">Acceso</span><strong>Solo lectura</strong><p>La integridad del registro está protegida.</p></article></section><section className="permission-note"><span>AUDITOR</span><p>Puede consultar datos, solicitudes e historial. No puede crear, modificar, aprobar ni verificar información.</p></section></RoleShell>;
}

