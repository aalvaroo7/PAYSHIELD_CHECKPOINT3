import { apiRequest } from "../../lib/api";

export type Supplier = {
  id: string;
  supplier_code: string;
  legal_name: string;
  contact_email: string | null;
  bank_account_holder: string;
  bank_iban_masked: string;
  bank_verified: boolean;
  is_active: boolean;
};

export type SupplierCreate = {
  supplier_code: string;
  legal_name: string;
  contact_email: string | null;
  bank_account_holder: string;
  bank_iban: string;
};

export type SupplierUpdate = Partial<Omit<SupplierCreate, "supplier_code">> & { is_active?: boolean };

type SupplierList = { items: Supplier[]; total: number };

export function listSuppliers(params: { search?: string; limit: number; offset?: number }): Promise<SupplierList> {
  const query = new URLSearchParams({ limit: String(params.limit), offset: String(params.offset ?? 0) });
  if (params.search) query.set("search", params.search);
  return apiRequest(`/suppliers?${query}`);
}

export function createSupplier(data: SupplierCreate): Promise<Supplier> {
  return apiRequest("/suppliers", { method: "POST", body: data });
}

export function updateSupplier(id: string, data: SupplierUpdate): Promise<Supplier> {
  return apiRequest(`/suppliers/${id}`, { method: "PATCH", body: data });
}

export function verifyBankAccount(id: string, note: string): Promise<Supplier> {
  return apiRequest(`/suppliers/${id}/verify-bank-account`, {
    method: "POST",
    body: { verification_method: "KNOWN_CONTACT_CHANNEL", note },
  });
}
