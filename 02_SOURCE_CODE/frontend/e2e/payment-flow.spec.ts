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
  await page.getByLabel("Password", { exact: true }).fill(PASSWORD);
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page.getByRole("region", { name: "Summary" })).toBeVisible();
  return page;
}

async function openSection(page: Page, name: string) {
  await page.getByRole("navigation").getByRole("link", { name, exact: true }).click();
  await expect(page.getByRole("heading", { level: 1, name })).toBeVisible();
}

async function openRequest(page: Page, invoice: string) {
  await openSection(page, "Requests");
  await page.getByRole("button", { name: `View invoice ${invoice}` }).click();
  return page.getByRole("dialog");
}

async function submitRequest(page: Page, invoice: string, amount: string, iban: string) {
  await openSection(page, "Requests");
  await page.getByRole("button", { name: "New request" }).click();
  const form = page.getByRole("dialog");
  await form.getByLabel("Supplier").selectOption({ label: "SUP-001 · Fictitious Supplies Ltd." });
  await form.getByLabel("Invoice number").fill(invoice);
  await form.getByLabel("Amount (EUR)").fill(amount);
  await form.getByLabel("Invoice date").fill("2026-01-15");
  await form.getByLabel("IBAN shown on the invoice").fill(iban);
  await form.getByRole("button", { name: "Save draft" }).click();
  await expect(page.getByRole("status")).toContainText("Draft saved");
  await page.getByRole("button", { name: `View invoice ${invoice}` }).click();
  await page.getByRole("dialog").getByRole("button", { name: "Submit" }).click();
  return page.getByRole("dialog");
}

test("un importe alto necesita dos aprobadores y todo queda en el historial", async ({ browser }) => {
  const invoice = `E2E-${Date.now()}`;
  const operator = await login(browser, "operator");
  await expect(await submitRequest(operator, invoice, "8500", VERIFIED_IBAN)).toContainText("Pending approval");

  const first = await openRequest(await login(browser, "approver"), invoice);
  await first.getByRole("button", { name: "Approve" }).click();
  await expect(first).toContainText("Pending second approval");
  await expect(first.getByRole("button", { name: "Approve" })).toHaveCount(0);

  const second = await openRequest(await login(browser, "approver2"), invoice);
  await second.getByRole("button", { name: "Approve" }).click();
  await expect(second.locator("dd").first()).toHaveText("Approved");

  const auditor = await login(browser, "auditor");
  await openSection(auditor, "Audit");
  await expect(auditor.getByRole("row").filter({ hasText: invoice }).filter({ hasText: "Approval recorded" })).toHaveCount(2);
});

test("un IBAN distinto del verificado bloquea la solicitud y solo puede rechazarse", async ({ browser }) => {
  const invoice = `E2E-${Date.now()}`;
  const operator = await login(browser, "operator");
  const blocked = await submitRequest(operator, invoice, "100", OTHER_IBAN);
  await expect(blocked).toContainText("R02");
  await expect(blocked.locator("dd").first()).toHaveText("Blocked");

  const dialog = await openRequest(await login(browser, "approver"), invoice);
  await expect(dialog.getByRole("button", { name: "Approve" })).toHaveCount(0);
  await dialog.getByLabel("Reason for rejection").fill("The IBAN is not the supplier's");
  await dialog.getByRole("button", { name: "Reject" }).click();
  await expect(dialog.locator("dd").first()).toHaveText("Rejected");
});

test("el logo lleva al inicio sin cerrar la sesión, y salir la cierra de verdad", async ({ browser }) => {
  const admin = await login(browser, "admin");
  await admin.getByRole("link", { name: "PayShield, home page" }).click();
  await expect(admin.getByText("Signed in")).toBeVisible();
  await admin.getByRole("navigation").getByRole("link", { name: "About us" }).click();
  await expect(admin.locator("#about")).toBeInViewport();
  await admin.locator("#login").getByRole("link", { name: "Go to my dashboard" }).click();
  await expect(admin.getByRole("region", { name: "Summary" })).toBeVisible();

  await admin.getByRole("button", { name: "Sign out" }).click();
  await admin.reload();
  await expect(admin.getByRole("button", { name: "Sign in" })).toBeVisible();
});
