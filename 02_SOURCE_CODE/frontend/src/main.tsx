import { FormEvent, useEffect, useState } from "react";
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { AuditPage } from "./features/audit/AuditPage";
import { OrganizationPage } from "./features/organization/OrganizationPage";
import { PaymentsPage } from "./features/payments/PaymentsPage";
import { SuppliersPage } from "./features/suppliers/SuppliersPage";
import { apiRequest, session, SESSION_EXPIRED_EVENT } from "./lib/api";
import { AdminPage } from "./pages/AdminPage";
import { ApproverPage } from "./pages/ApproverPage";
import { AuditorPage } from "./pages/AuditorPage";
import { OperatorPage } from "./pages/OperatorPage";
import "./styles/base.css";
import "./styles/landing.css";
import "./styles/refinement.css";
import "./styles/suppliers.css";

type Role = "ADMIN" | "OPERATOR" | "APPROVER" | "AUDITOR";
type User = { id: string; full_name: string; email: string; role: Role; organization_id: string };
type LoginResponse = { access_token: string; user: User };

function LoginPanel({ onLogin }: { onLogin: (user: User, token: string) => void }) {
  const [email, setEmail] = useState("operator@demo.local");
  const [password, setPassword] = useState("DemoPassword-OnlyForLocal");
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setIsLoading(true);
    try {
      const data = await apiRequest<LoginResponse>("/auth/login", { method: "POST", body: { email, password } });
      onLogin(data.user, data.access_token);
    } catch (requestError) {
      setError(requestError instanceof Error ? requestError.message : "No se pudo conectar con la API");
    } finally {
      setIsLoading(false);
    }
  }

  return <form id="login" className="login-panel" onSubmit={handleSubmit}>
    <div className="panel-mark">PS<span>·</span></div>
    <p className="section-label">Acceso seguro</p>
    <h2>Hola de nuevo.<br /><span>Identifícate.</span></h2>
    <p className="panel-copy">Entra en tu espacio de control y continúa protegiendo cada decisión.</p>
    <label>Email<input type="email" value={email} onChange={(event) => setEmail(event.target.value)} required /></label>
    <label>Contraseña<input type="password" value={password} onChange={(event) => setPassword(event.target.value)} required /></label>
    {error && <p className="error-message" role="alert">{error}</p>}
    <button className="login-button" disabled={isLoading}>{isLoading ? "Comprobando…" : "Identificarse"}<span>↗</span></button>
    <p className="demo-hint">Demo local · operator@demo.local</p>
  </form>;
}

function LandingPage({ onLogin }: { onLogin: (user: User, token: string) => void }) {
  return <div className="landing-page">
    <header className="topbar"><a className="brand" href="#top"><span className="brand-symbol">✦</span> payshield</a><nav><a href="#initiative">Nuestra iniciativa</a><a href="#about">Quiénes somos</a><a href="#contact">Contacto</a></nav><a className="topbar-cta" href="#login">Identificarse <span>↗</span></a></header>
    <main id="top"><section className="hero"><div className="hero-copy"><p className="section-label">Seguridad que avanza contigo</p><h1>El control<br /><em>empieza</em><br />por dentro.</h1><p className="hero-description">PayShield convierte tus procesos de pago en decisiones claras, trazables y protegidas.</p><div className="hero-actions"><a className="primary-cta" href="#login">Comenzar ahora <span>↗</span></a><a className="text-cta" href="#initiative">Conoce la iniciativa <span>↓</span></a></div></div><div className="hero-art" aria-label="Panel visual de control de riesgo"><div className="art-glow" /><div className="orbit orbit-one" /><div className="orbit orbit-two" /><div className="signal-card signal-main"><span className="signal-icon">✓</span><div><small>CONTROL ACTIVO</small><strong>Pago protegido</strong></div><b>98%</b></div><div className="signal-card signal-risk"><span className="signal-icon warning">!</span><div><small>REVISIÓN</small><strong>Señal detectada</strong></div></div><div className="art-word">TRUST<br /><span>BY DESIGN</span></div></div></section><section id="initiative" className="feature-strip"><div><span className="feature-number">01</span><strong>Claridad</strong><p>Decisiones que todo el equipo puede entender.</p></div><div><span className="feature-number">02</span><strong>Control</strong><p>Roles y responsabilidades en el lugar correcto.</p></div><div><span className="feature-number">03</span><strong>Confianza</strong><p>Una historia completa de cada acción.</p></div></section><section id="about" className="about-section"><p className="section-label">Nuestra iniciativa</p><h2>Pequeños equipos.<br /><em>Grandes controles.</em></h2><p>PayShield ayuda a las pymes a proteger sus pagos sin cambiar las herramientas que ya conocen.</p></section><section id="contact" className="contact-section"><span>¿Hablamos?</span><a href="mailto:hola@payshield.local">hola@payshield.local ↗</a></section><LoginPanel onLogin={onLogin} /></main><footer>PAYSHIELD / CONTROL INTERNO PARA PAGOS SEGUROS <span>© 2026</span></footer>
  </div>;
}

function useLocationHash(): string {
  const [hash, setHash] = useState(window.location.hash);
  useEffect(() => {
    function handleHashChange() {
      setHash(window.location.hash);
      window.scrollTo(0, 0);
    }
    window.addEventListener("hashchange", handleHashChange);
    return () => window.removeEventListener("hashchange", handleHashChange);
  }, []);
  return hash;
}

function RolePage({ user, onLogout }: { user: User; onLogout: () => void }) {
  const hash = useLocationHash();
  const commonProps = { user, onLogout };
  if (hash === "#/proveedores") return <SuppliersPage {...commonProps} />;
  if (hash === "#/solicitudes") return <PaymentsPage {...commonProps} />;
  if (hash === "#/auditoria" && (user.role === "ADMIN" || user.role === "AUDITOR")) return <AuditPage {...commonProps} />;
  if (hash === "#/organizacion" && user.role === "ADMIN") return <OrganizationPage {...commonProps} />;
  if (user.role === "ADMIN") return <AdminPage {...commonProps} />;
  if (user.role === "APPROVER") return <ApproverPage {...commonProps} />;
  if (user.role === "AUDITOR") return <AuditorPage {...commonProps} />;
  return <OperatorPage {...commonProps} />;
}

function App() {
  const [user, setUser] = useState<User | null>(null);
  useEffect(() => {
    window.addEventListener(SESSION_EXPIRED_EVENT, handleLogout);
    if (session.getToken()) apiRequest<User>("/auth/me").then(setUser).catch(() => session.clear());
    return () => window.removeEventListener(SESSION_EXPIRED_EVENT, handleLogout);
  }, []);
  function handleLogin(nextUser: User, token: string) {
    session.start(token);
    window.location.hash = "#/panel";
    setUser(nextUser);
  }
  function handleLogout() {
    session.clear();
    setUser(null);
  }
  return user ? <RolePage user={user} onLogout={handleLogout} /> : <LandingPage onLogin={handleLogin} />;
}

createRoot(document.getElementById("root")!).render(<StrictMode><App /></StrictMode>);

