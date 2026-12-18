import { FormEvent, useEffect, useState } from "react";
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { AdminPage } from "./pages/AdminPage";
import { ApproverPage } from "./pages/ApproverPage";
import { AuditorPage } from "./pages/AuditorPage";
import { OperatorPage } from "./pages/OperatorPage";
import "./styles/base.css";
import "./styles/landing.css";
import "./styles/refinement.css";

type Role = "ADMIN" | "OPERATOR" | "APPROVER" | "AUDITOR";
type User = { full_name: string; email: string; role: Role; organization_id: string };
type LoginResponse = { access_token: string; user: User };
type ApiErrorPayload = { detail?: string | Array<{ msg?: string }> | Record<string, unknown>; error?: { message?: string } };
const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000/api/v1";

function getApiErrorMessage(payload: unknown, status: number): string {
  if (typeof payload === "object" && payload !== null) {
    const data = payload as ApiErrorPayload;
    if (typeof data.detail === "string") return data.detail;
    if (Array.isArray(data.detail)) return data.detail.map((item) => item.msg ?? "Datos no válidos").join(". ");
    if (data.error?.message) return data.error.message;
  }
  return `No se pudo iniciar sesión (HTTP ${status})`;
}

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
      const response = await fetch(`${API_URL}/auth/login`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ email, password }) });
      const data = (await response.json()) as LoginResponse | { detail?: string };
      if (!response.ok) throw new Error(getApiErrorMessage(data, response.status));
      onLogin((data as LoginResponse).user, (data as LoginResponse).access_token);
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

function RolePage({ user, onLogout }: { user: User; onLogout: () => void }) {
  const commonProps = { user, onLogout };
  if (user.role === "ADMIN") return <AdminPage {...commonProps} />;
  if (user.role === "APPROVER") return <ApproverPage {...commonProps} />;
  if (user.role === "AUDITOR") return <AuditorPage {...commonProps} />;
  return <OperatorPage {...commonProps} />;
}

function App() {
  const [user, setUser] = useState<User | null>(null);
  useEffect(() => {
    const token = localStorage.getItem("payshield_token");
    if (!token) return;
    fetch(`${API_URL}/auth/me`, { headers: { Authorization: `Bearer ${token}` } })
      .then(async (response) => response.ok ? (await response.json()) as User : null)
      .then((currentUser) => currentUser ? setUser(currentUser) : localStorage.removeItem("payshield_token"))
      .catch(() => localStorage.removeItem("payshield_token"));
  }, []);
  function handleLogin(nextUser: User, token: string) { localStorage.setItem("payshield_token", token); setUser(nextUser); }
  function handleLogout() { localStorage.removeItem("payshield_token"); setUser(null); }
  return user ? <RolePage user={user} onLogout={handleLogout} /> : <LandingPage onLogin={handleLogin} />;
}

createRoot(document.getElementById("root")!).render(<StrictMode><App /></StrictMode>);

