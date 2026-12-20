import { PaymentsCard } from "../features/payments/PaymentsCard";
import { SupplierCard } from "../features/suppliers/SupplierCard";
import { RoleShell, RoleUser } from "./RoleShell";
import "../styles/operator.css";

export function OperatorPage({ user, onLogout }: { user: RoleUser; onLogout: () => void }) {
  return <RoleShell user={user} onLogout={onLogout} className="operator-page" title="Haz que cada pago cuente." subtitle="Prepara solicitudes claras y envíalas a una revisión independiente."><section className="role-grid"><PaymentsCard className="role-hero-card" kicker="Solicitudes de pago" caption="registradas en tu organización" action="Gestionar solicitudes" /><SupplierCard caption="registrados" action="Gestionar proveedores" /><article className="role-card dark-card"><span className="card-kicker">Próximo paso</span><strong>Revisa</strong><p>que el IBAN y la factura coinciden antes de enviar.</p></article></section><section className="permission-note"><span>OPERATOR</span><p>Puede gestionar proveedores y sus cuentas, y crear o enviar solicitudes. No puede verificar cuentas ni aprobar solicitudes.</p></section></RoleShell>;
}

