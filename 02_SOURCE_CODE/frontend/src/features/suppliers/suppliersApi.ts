import { apiRequest } from "../../lib/api";

export type AccountStatus = "PENDING_VERIFICATION" | "VERIFIED" | "REJECTED" | "SUPERSEDED";

export type BankAccount = {
  id: string;
  account_holder: string;
  iban_masked: string;
  status: AccountStatus;
  requested_by: string | null;
  requested_at: string;
  verified_at: string | null;
  verification_method: VerificationMethod | null;
  verification_note: string | null;
};

export type BankAccountCreate = { account_holder: string; iban: string };

export type Supplier = {
  id: string;
  supplier_code: string;
  legal_name: string;
  tax_id: string | null;
  contact_email: string | null;
  contact_phone: string | null;
  is_active: boolean;
  active_account: BankAccount | null;
  pending_account: BankAccount | null;
};

type SupplierDetails = Pick<Supplier, "legal_name" | "tax_id" | "contact_email" | "contact_phone">;

export type SupplierCreate = SupplierDetails & { supplier_code: string; bank_account: BankAccountCreate };

export type SupplierUpdate = Partial<SupplierDetails> & { is_active?: boolean };

export type VerificationMethod = "KNOWN_CONTACT_CHANNEL" | "PHONE_CALL" | "IN_PERSON";

export type Verification = { result: "VERIFIED" | "REJECTED"; verification_method: VerificationMethod; note: string };

type SupplierList = { items: Supplier[]; total: number };

export function listSuppliers(params: { search?: string; limit: number; offset?: number }): Promise<SupplierList> {
  const query = new URLSearchParams({ limit: String(params.limit), offset: String(params.offset ?? 0) });
  if (params.search) query.set("search", params.search);
  return apiRequest(`/suppliers?${query}`);
}

/** Every supplier of the organization, for selectors. The API returns at most 100 per page. */
export async function listAllSuppliers(): Promise<Supplier[]> {
  const suppliers: Supplier[] = [];
  for (;;) {
    const page = await listSuppliers({ limit: 100, offset: suppliers.length });
    suppliers.push(...page.items);
    if (page.items.length === 0 || suppliers.length >= page.total) return suppliers;
  }
}

export function createSupplier(data: SupplierCreate): Promise<Supplier> {
  return apiRequest("/suppliers", { method: "POST", body: data });
}

export function updateSupplier(id: string, data: SupplierUpdate): Promise<Supplier> {
  return apiRequest(`/suppliers/${id}`, { method: "PATCH", body: data });
}

export function listBankAccounts(supplierId: string): Promise<BankAccount[]> {
  return apiRequest(`/suppliers/${supplierId}/bank-accounts`);
}

export function registerBankAccount(supplierId: string, data: BankAccountCreate): Promise<BankAccount> {
  return apiRequest(`/suppliers/${supplierId}/bank-accounts`, { method: "POST", body: data });
}

export function verifyBankAccount(supplierId: string, accountId: string, data: Verification): Promise<BankAccount> {
  return apiRequest(`/suppliers/${supplierId}/bank-accounts/${accountId}/verification`, { method: "POST", body: data });
}
