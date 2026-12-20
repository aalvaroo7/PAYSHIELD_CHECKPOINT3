import { expect, test } from "@playwright/test";
import type { Browser, Page } from "@playwright/test";

const PASSWORD = "DemoPassword-OnlyForLocal";
const VERIFIED_IBAN = "ES0000000000000000001234";
const OTHER_IBAN = "ES0000000000000000006666";

/** Each person uses their own browser context, with their own session. */
async function login(browser: Browser, name: string): Promise<Page> {
  const page = await (await browser.newContext()).newPage();
  await page.goto("/");
  await page.getByLabel("Email").fill(`${name}@demo.local`);
  await page.getByLabel("Contraseña", { exact: true }).fill(PASSWORD);
  await page.getByRole("button", { name: "Identificarse" }).click();
  await expect(page.getByRole("region", { name: "Resumen" })).toBeVisible();
  return page;
}

async function openSection(page: Page, name: string) {
  await page.getByRole("navigation").getByRole("link", { name, exact: true }).click();
  await expect(page.getByRole("heading", { level: 1, name })).toBeVisible();
}

async function openRequest(page: Page, invoice: string) {
  await openSection(page, "Solicitudes");
  await page.getByRole("button", { name: `Ver factura ${invoice}` }).click();
  return page.getByRole("dialog");
}

async function submitRequest(page: Page, invoice: string, amount: string, iban: string) {
  await openSection(page, "Solicitudes");
  await page.getByRole("button", { name: "Nueva solicitud" }).click();
  const form = page.getByRole("dialog");
  await form.getByLabel("Proveedor").selectOption({ label: "SUP-001 · Suministros Ficticios S.L." });
  await form.getByLabel("Número de factura").fill(invoice);
  await form.getByLabel("Importe (EUR)").fill(amount);
  await form.getByLabel("Fecha de la factura").fill("2026-01-15");
  await form.getByLabel("IBAN que figura en la factura").fill(iban);
  await form.getByRole("button", { name: "Guardar borrador" }).click();
  await expect(page.getByRole("status")).toContainText("Borrador guardado");
  await page.getByRole("button", { name: `Ver factura ${invoice}` }).click();
  await page.getByRole("dialog").getByRole("button", { name: "Enviar" }).click();
  return page.getByRole("dialog");
}

test("un importe alto necesita dos aprobadores y todo queda en el historial", async ({ browser }) => {
  const invoice = `E2E-${Date.now()}`;
  const operator = await login(browser, "operator");
  await expect(await submitRequest(operator, invoice, "8500", VERIFIED_IBAN)).toContainText("Pendiente de aprobación");

  const first = await openRequest(await login(browser, "approver"), invoice);
  await first.getByRole("button", { name: "Aprobar" }).click();
  await expect(first).toContainText("Pendiente de segunda aprobación");
  await expect(first.getByRole("button", { name: "Aprobar" })).toHaveCount(0);

  const second = await openRequest(await login(browser, "approver2"), invoice);
  await second.getByRole("button", { name: "Aprobar" }).click();
  await expect(second.locator("dd").first()).toHaveText("Aprobada");

  const auditor = await login(browser, "auditor");
  await openSection(auditor, "Auditoría");
  await expect(auditor.getByRole("row").filter({ hasText: invoice }).filter({ hasText: "Aprobación registrada" })).toHaveCount(2);
});

test("un IBAN distinto del verificado bloquea la solicitud y solo puede rechazarse", async ({ browser }) => {
  const invoice = `E2E-${Date.now()}`;
  const operator = await login(browser, "operator");
  const blocked = await submitRequest(operator, invoice, "100", OTHER_IBAN);
  await expect(blocked).toContainText("R02");
  await expect(blocked.locator("dd").first()).toHaveText("Bloqueada");

  const dialog = await openRequest(await login(browser, "approver"), invoice);
  await expect(dialog.getByRole("button", { name: "Aprobar" })).toHaveCount(0);
  await dialog.getByLabel("Motivo del rechazo").fill("El IBAN no es el del proveedor");
  await dialog.getByRole("button", { name: "Rechazar" }).click();
  await expect(dialog.locator("dd").first()).toHaveText("Rechazada");
});

test("el logo lleva al inicio sin cerrar la sesión, y salir la cierra de verdad", async ({ browser }) => {
  const admin = await login(browser, "admin");
  await admin.getByRole("link", { name: "PayShield, página inicial" }).click();
  await expect(admin.getByText("Sesión iniciada")).toBeVisible();
  await admin.getByRole("navigation").getByRole("link", { name: "Quiénes somos" }).click();
  await expect(admin.locator("#about")).toBeInViewport();
  await admin.locator("#login").getByRole("link", { name: "Ir a mi panel" }).click();
  await expect(admin.getByRole("region", { name: "Resumen" })).toBeVisible();

  await admin.getByRole("button", { name: "Cerrar sesión" }).click();
  await admin.reload();
  await expect(admin.getByRole("button", { name: "Identificarse" })).toBeVisible();
});
