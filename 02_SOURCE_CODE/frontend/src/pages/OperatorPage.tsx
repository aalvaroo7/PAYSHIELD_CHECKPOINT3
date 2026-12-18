import { RoleShell, RoleUser } from "./RoleShell";
import "../styles/operator.css";

export function OperatorPage({ user, onLogout }: { user: RoleUser; onLogout: () => void }) {
  return <RoleShell user={user} onLogout={onLogout} className="operator-page" title="Haz que cada pago cuente." subtitle="Prepara solicitudes claras y envíalas a una revisión independiente."><section className="role-grid"><article className="role-hero-card"><span className="card-kicker">Tus solicitudes</span><strong>08</strong><p>en proceso de revisión</p><button>Nueva solicitud <b>＋</b></button></article><article className="role-card"><span className="card-kicker">Proveedores</span><strong>12</strong><p>disponibles para consultar</p><button>Consultar proveedores</button></article><article className="role-card dark-card"><span className="card-kicker">Próximo paso</span><strong>Revisa</strong><p>que el IBAN y la factura coinciden antes de enviar.</p></article></section><section className="permission-note"><span>OPERATOR</span><p>Puede consultar proveedores y crear o enviar solicitudes. No puede aprobar ni verificar solicitudes propias.</p></section></RoleShell>;
}

