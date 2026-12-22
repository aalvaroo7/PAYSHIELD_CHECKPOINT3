import { useEffect, useState } from "react";
import type { FormEvent } from "react";
import { PasswordField } from "./components/PasswordField";
import { AuditPage } from "./features/audit/AuditPage";
import { OrganizationPage } from "./features/organization/OrganizationPage";
import { PaymentsPage } from "./features/payments/PaymentsPage";
import { SuppliersPage } from "./features/suppliers/SuppliersPage";
import { apiRequest, SESSION_EXPIRED_EVENT } from "./lib/api";
import { AdminPage } from "./pages/AdminPage";
import { ApproverPage } from "./pages/ApproverPage";
import { AuditorPage } from "./pages/AuditorPage";
import { OperatorPage } from "./pages/OperatorPage";

type Role = "ADMIN" | "OPERATOR" | "APPROVER" | "AUDITOR";
type User = { id: string; full_name: string; email: string; role: Role; organization_id: string };

function LoginPanel({ onLogin }: { onLogin: (user: User) => void }) {
  const [email, setEmail] = useState("operator@demo.local");
  const [password, setPassword] = useState("DemoPassword-OnlyForLocal");
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setIsLoading(true);
    try {
      onLogin(await apiRequest<User>("/auth/login", { method: "POST", body: { email, password } }));
    } catch (requestError) {
      setError(requestError instanceof Error ? requestError.message : "Could not connect to the API");
    } finally {
      setIsLoading(false);
    }
  }

  return <form id="login" className="login-panel" onSubmit={handleSubmit}>
    <div className="panel-mark">PS<span>·</span></div>
    <p className="section-label">Secure access</p>
    <h2>Welcome back.<br /><span>Sign in.</span></h2>
    <p className="panel-copy">Enter your control space and keep protecting every decision.</p>
    <label>Email<input type="email" value={email} onChange={(event) => setEmail(event.target.value)} required /></label>
    <PasswordField label="Password" autoComplete="current-password" value={password} onChange={(event) => setPassword(event.target.value)} required />
    {error && <p className="error-message" role="alert">{error}</p>}
    <button className="login-button" disabled={isLoading}>{isLoading ? "Checking…" : "Sign in"}<span>↗</span></button>
    <p className="demo-hint">Local demo · operator@demo.local</p>
  </form>;
}

function WelcomePanel({ user }: { user: User }) {
  return <section id="login" className="login-panel">
    <div className="panel-mark">PS<span>·</span></div>
    <p className="section-label">Signed in</p>
    <h2>Hello,<br /><span>{user.full_name}.</span></h2>
    <a className="login-button" href="#/dashboard">Go to my dashboard<span>↗</span></a>
  </section>;
}

function LandingPage({ user, onLogin }: { user: User | null; onLogin: (user: User) => void }) {
  return <div className="landing-page">
    <header className="topbar"><a className="brand" href="#top"><span className="brand-symbol">✦</span> payshield</a><nav><a href="#initiative">Our initiative</a><a href="#about">About us</a><a href="#contact">Contact</a></nav><a className="topbar-cta" href={user ? "#/dashboard" : "#login"}>{user ? "Go to my dashboard" : "Sign in"} <span>↗</span></a></header>
    <main id="top"><section className="hero"><div className="hero-copy"><p className="section-label">Security that grows with you</p><h1>Control<br /><em>starts</em><br />from within.</h1><p className="hero-description">PayShield turns your payment processes into clear, traceable and protected decisions.</p><div className="hero-actions"><a className="primary-cta" href={user ? "#/dashboard" : "#login"}>{user ? "Go to my dashboard" : "Get started"} <span>↗</span></a><a className="text-cta" href="#initiative">Discover the initiative <span>↓</span></a></div></div><div className="hero-art" aria-label="Visual risk control panel"><div className="art-glow" /><div className="orbit orbit-one" /><div className="orbit orbit-two" /><div className="signal-card signal-main"><span className="signal-icon">✓</span><div><small>ACTIVE CONTROL</small><strong>Protected payment</strong></div><b>98%</b></div><div className="signal-card signal-risk"><span className="signal-icon warning">!</span><div><small>REVIEW</small><strong>Signal detected</strong></div></div><div className="art-word">TRUST<br /><span>BY DESIGN</span></div></div></section><section id="initiative" className="feature-strip"><div><span className="feature-number">01</span><strong>Clarity</strong><p>Decisions the whole team can understand.</p></div><div><span className="feature-number">02</span><strong>Control</strong><p>Roles and responsibilities in the right place.</p></div><div><span className="feature-number">03</span><strong>Trust</strong><p>A complete history of every action.</p></div></section><section id="about" className="about-section"><p className="section-label">Our initiative</p><h2>Small teams.<br /><em>Strong controls.</em></h2><p>PayShield helps small businesses protect their payments without changing the tools they already know.</p></section><section id="contact" className="contact-section"><span>Let's talk.</span><a href="mailto:hello@payshield.local">hello@payshield.local ↗</a></section>{user ? <WelcomePanel user={user} /> : <LoginPanel onLogin={onLogin} />}</main><footer>PAYSHIELD / INTERNAL CONTROL FOR SAFE PAYMENTS <span>© 2026</span></footer>
  </div>;
}

function useLocationHash(): string {
  const [hash, setHash] = useState(window.location.hash);
  useEffect(() => {
    function handleHashChange() {
      setHash(window.location.hash);
      // The other hashes are sections of the landing page: the browser scrolls to them.
      if (window.location.hash.startsWith("#/")) window.scrollTo(0, 0);
    }
    window.addEventListener("hashchange", handleHashChange);
    return () => window.removeEventListener("hashchange", handleHashChange);
  }, []);
  return hash;
}

function RolePage({ user, hash, onLogout }: { user: User; hash: string; onLogout: () => void }) {
  const commonProps = { user, onLogout };
  if (hash === "#/suppliers") return <SuppliersPage {...commonProps} />;
  if (hash === "#/requests") return <PaymentsPage {...commonProps} />;
  if (hash === "#/audit" && (user.role === "ADMIN" || user.role === "AUDITOR")) return <AuditPage {...commonProps} />;
  if (hash === "#/organization" && user.role === "ADMIN") return <OrganizationPage {...commonProps} />;
  if (user.role === "ADMIN") return <AdminPage {...commonProps} />;
  if (user.role === "APPROVER") return <ApproverPage {...commonProps} />;
  if (user.role === "AUDITOR") return <AuditorPage {...commonProps} />;
  return <OperatorPage {...commonProps} />;
}

export function App() {
  const [user, setUser] = useState<User | null>(null);
  const [isChecking, setIsChecking] = useState(true);
  const hash = useLocationHash();

  useEffect(() => {
    function handleExpired() {
      setUser(null);
    }
    window.addEventListener(SESSION_EXPIRED_EVENT, handleExpired);
    // Earlier versions kept the token here.
    localStorage.removeItem("payshield_token");
    apiRequest<User>("/auth/me").then(setUser).catch(() => undefined).finally(() => setIsChecking(false));

    // All the tabs of a browser share the session: another person may have logged in from a different one.
    function handleFocus() {
      apiRequest<User>("/auth/me")
        .then((latest) => setUser((current) => (current?.id === latest.id ? current : latest)))
        .catch(() => undefined);
    }
    window.addEventListener("focus", handleFocus);
    return () => {
      window.removeEventListener(SESSION_EXPIRED_EVENT, handleExpired);
      window.removeEventListener("focus", handleFocus);
    };
  }, []);

  function handleLogin(nextUser: User) {
    window.location.hash = "#/dashboard";
    setUser(nextUser);
  }

  async function handleLogout() {
    try {
      await apiRequest("/auth/logout", { method: "POST" });
    } catch {
      // The cookie is still there: do not pretend that the session is closed.
      window.alert("Could not sign out. Please try again.");
      return;
    }
    setUser(null);
    window.scrollTo(0, 0);
  }

  if (isChecking) return <div className="landing-page session-check" aria-busy="true" />;
  const isLanding = hash === "#/home" || (hash !== "" && !hash.startsWith("#/"));
  return user && !isLanding
    ? <RolePage key={user.id} user={user} hash={hash} onLogout={handleLogout} />
    : <LandingPage user={user} onLogin={handleLogin} />;
}
