import { cleanup, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import { App } from "./App";

const OPERATOR = { id: "1", email: "operator@demo.local", full_name: "Operador Demo", role: "OPERATOR", organization_id: "1" };
const SUMMARY = {
  drafts: 3, pending_approval: 14, blocked: 5, approved: 6, rejected: 7,
  pending_bank_accounts: 8, suppliers: 9, active_users: 10, audit_events: 11,
};

/** Answers like the backend, with or without a session. */
function mockApi(initialUser: typeof OPERATOR | null, loginStatus = 200) {
  let user = initialUser;
  const api = vi.fn<(url: string, options?: RequestInit) => Promise<Response>>(async (url) => {
    if (url.endsWith("/auth/login")) {
      if (loginStatus !== 200) return Response.json({ detail: "Email o contraseña incorrectos" }, { status: loginStatus });
      user = OPERATOR;
      return Response.json(user);
    }
    if (url.endsWith("/auth/logout")) {
      user = null;
      return new Response(null, { status: 204 });
    }
    if (!user) return Response.json({ detail: "No autenticado" }, { status: 401 });
    return Response.json(url.endsWith("/auth/me") ? user : SUMMARY);
  });
  vi.stubGlobal("fetch", api);
  return api;
}

beforeEach(() => {
  window.location.hash = "";
  vi.stubGlobal("scrollTo", vi.fn());
});
afterEach(cleanup);

async function fillLogin() {
  // The form comes filled in with the demo account.
  const email = await screen.findByLabelText("Email");
  await userEvent.clear(email);
  await userEvent.type(email, OPERATOR.email);
  await userEvent.clear(screen.getByLabelText("Contraseña"));
  await userEvent.type(screen.getByLabelText("Contraseña"), "una-clave-larga");
  await userEvent.click(screen.getByRole("button", { name: /Identificarse/ }));
}

test("entrar muestra el panel con las cifras del backend y no guarda nada en el navegador", async () => {
  const api = mockApi(null);
  render(<App />);
  await fillLogin();

  expect(await screen.findByText("14")).toBeTruthy();
  expect(localStorage.length).toBe(0);
  expect(api.mock.calls.every(([, options]) => options?.credentials === "include")).toBe(true);
});

test("unas credenciales incorrectas muestran el motivo", async () => {
  mockApi(null, 401);
  render(<App />);
  await fillLogin();

  expect((await screen.findByRole("alert")).textContent).toContain("Email o contraseña incorrectos");
});

test("la contraseña puede verse y volver a ocultarse", async () => {
  mockApi(null);
  render(<App />);
  const input = await screen.findByLabelText("Contraseña");

  expect(input.getAttribute("type")).toBe("password");
  await userEvent.click(screen.getByRole("button", { name: "Mostrar contraseña" }));
  expect(input.getAttribute("type")).toBe("text");
  await userEvent.click(screen.getByRole("button", { name: "Ocultar contraseña" }));
  expect(input.getAttribute("type")).toBe("password");
});

test("un rol no puede abrir una página que no le corresponde", async () => {
  mockApi(OPERATOR);
  window.location.hash = "#/organizacion";
  render(<App />);

  expect(await screen.findByRole("region", { name: "Resumen" })).toBeTruthy();
  expect(screen.queryByRole("link", { name: "Organización" })).toBeNull();
});

test("una sesión caducada devuelve al inicio", async () => {
  const api = mockApi(OPERATOR);
  render(<App />);
  await screen.findByText("14");

  api.mockImplementation(async () => Response.json({ detail: "No autenticado" }, { status: 401 }));
  await userEvent.click(screen.getByRole("link", { name: "Solicitudes" }));
  expect(await screen.findByRole("button", { name: /Identificarse/ })).toBeTruthy();
});

test("al volver a la pestaña se muestra a quien ha entrado desde otra", async () => {
  const api = mockApi(OPERATOR);
  render(<App />);
  await screen.findByText("Operador Demo");

  const approver = { ...OPERATOR, id: "2", full_name: "Aprobador Demo", role: "APPROVER" };
  api.mockImplementation(async (url) => Response.json(url.endsWith("/auth/me") ? approver : SUMMARY));
  window.dispatchEvent(new Event("focus"));
  expect(await screen.findByText("Aprobador Demo")).toBeTruthy();
  expect(screen.queryByText("Operador Demo")).toBeNull();
});
