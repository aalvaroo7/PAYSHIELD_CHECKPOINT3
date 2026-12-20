import { useEffect, useState } from "react";
import type { FormEvent } from "react";
import { FormDialog, text } from "../../components/FormDialog";
import { PasswordField } from "../../components/PasswordField";
import { apiRequest } from "../../lib/api";
import { RoleShell } from "../../pages/RoleShell";
import type { RoleUser } from "../../pages/RoleShell";

type Member = { id: string; full_name: string; email: string; role: string; is_active: boolean };
type Organization = { name: string; approval_threshold_eur: string };

const ROLES = [
  ["OPERATOR", "Operador: proveedores y solicitudes"],
  ["APPROVER", "Aprobador: verifica cuentas y decide"],
  ["AUDITOR", "Auditor: solo lectura"],
  ["ADMIN", "Administrador: usuarios y configuración"],
];

function getMessage(error: unknown): string {
  return error instanceof Error ? error.message : "No se pudo completar la operación.";
}

export function OrganizationPage({ user, onLogout }: { user: RoleUser; onLogout: () => void }) {
  const [organization, setOrganization] = useState<Organization | null>(null);
  const [members, setMembers] = useState<Member[] | null>(null);
  const [isCreating, setIsCreating] = useState(false);
  const [isSaving, setIsSaving] = useState(false);
  const [notice, setNotice] = useState("");
  const [error, setError] = useState("");

  function loadMembers(): Promise<void> {
    return apiRequest<Member[]>("/users").then(setMembers);
  }

  useEffect(() => {
    Promise.all([apiRequest<Organization>("/organization").then(setOrganization), loadMembers()])
      .catch((requestError: unknown) => setError(getMessage(requestError)));
  }, []);

  async function save(action: () => Promise<unknown>, message: string) {
    setError("");
    setNotice("");
    setIsSaving(true);
    try {
      await action();
      setNotice(message);
    } catch (requestError) {
      setError(getMessage(requestError));
    } finally {
      setIsSaving(false);
    }
  }

  function handleThreshold(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const approval_threshold_eur = text(new FormData(event.currentTarget), "threshold");
    void save(
      async () => setOrganization(await apiRequest<Organization>("/organization", { method: "PATCH", body: { approval_threshold_eur } })),
      "Umbral actualizado. Las solicitudes ya enviadas no necesitarán menos aprobaciones que antes.",
    );
  }

  function toggle(member: Member) {
    void save(async () => {
      await apiRequest(`/users/${member.id}`, { method: "PATCH", body: { is_active: !member.is_active } });
      await loadMembers();
    }, `${member.full_name}: cuenta ${member.is_active ? "desactivada" : "reactivada"}.`);
  }

  async function handleCreate(data: FormData) {
    await apiRequest("/users", {
      method: "POST",
      body: { full_name: text(data, "full_name"), email: text(data, "email"), role: text(data, "role"), password: String(data.get("password")) },
    });
    setIsCreating(false);
    setError("");
    setNotice("Usuario creado. Comunícale su contraseña por un canal seguro.");
    await loadMembers().catch((requestError: unknown) => setError(getMessage(requestError)));
  }

  return <RoleShell user={user} onLogout={onLogout} className="payments-page" title="Organización" subtitle={organization ? `${organization.name}: personas con acceso y control de importes altos.` : "Personas con acceso y control de importes altos."}>
    {notice && <p className="notice-message" role="status">{notice}</p>}
    {error && <p className="error-message" role="alert">{error}</p>}

    <section className="organization-section" aria-labelledby="threshold-title">
      <h2 id="threshold-title">Doble aprobación</h2>
      <p className="dialog-note">Las solicitudes de este importe o superior necesitan dos aprobadores distintos.</p>
      {organization && <form className="suppliers-toolbar threshold-form" onSubmit={handleThreshold}>
        <label>Umbral (EUR)<input key={organization.approval_threshold_eur} name="threshold" type="number" min="0.01" step="0.01" defaultValue={organization.approval_threshold_eur} required /></label>
        <button className="secondary-button" disabled={isSaving}>Guardar umbral</button>
      </form>}
    </section>

    <section className="organization-section" aria-labelledby="users-title">
      <div className="suppliers-toolbar"><h2 id="users-title">Usuarios</h2><button className="primary-button" onClick={() => setIsCreating(true)}>Nuevo usuario</button></div>
      {members && <div className="suppliers-table-wrapper"><table className="suppliers-table">
        <thead><tr><th>Nombre</th><th>Email</th><th>Rol</th><th>Estado</th><th>Acciones</th></tr></thead>
        <tbody>{members.map((member) => <tr key={member.id}>
          <td>{member.full_name}</td>
          <td>{member.email}</td>
          <td>{member.role}</td>
          <td><span className={`account-status ${member.is_active ? "" : "blocked"}`}>{member.is_active ? "Activo" : "Desactivado"}</span></td>
          <td>{member.id === user.id ? "Tu cuenta" : <button className="secondary-button" disabled={isSaving} aria-label={`${member.is_active ? "Desactivar" : "Reactivar"} a ${member.full_name}`} onClick={() => toggle(member)}>{member.is_active ? "Desactivar" : "Reactivar"}</button>}</td>
        </tr>)}</tbody>
      </table></div>}
    </section>

    {isCreating && <FormDialog title="Nuevo usuario" submitLabel="Crear usuario" onSubmit={handleCreate} onClose={() => setIsCreating(false)}>
      <label>Nombre<input name="full_name" maxLength={120} required /></label>
      <label>Email<input name="email" type="email" autoComplete="off" maxLength={255} required /></label>
      <label>Rol<select name="role" defaultValue="OPERATOR">{ROLES.map(([value, label]) => <option key={value} value={value}>{label}</option>)}</select></label>
      <PasswordField label="Contraseña inicial (mínimo 12 caracteres)" name="password" autoComplete="new-password" minLength={12} maxLength={128} required />
    </FormDialog>}
  </RoleShell>;
}
