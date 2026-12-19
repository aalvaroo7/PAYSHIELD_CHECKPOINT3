const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000/api/v1";
const TOKEN_KEY = "payshield_token";

export const SESSION_EXPIRED_EVENT = "payshield:session-expired";

export const session = {
  getToken: () => localStorage.getItem(TOKEN_KEY),
  start: (token: string) => localStorage.setItem(TOKEN_KEY, token),
  clear: () => localStorage.removeItem(TOKEN_KEY),
};

type ApiErrorPayload = {
  detail?: string | Array<{ msg?: string }>;
  error?: { message?: string; details?: { fields?: Record<string, string> } };
};

function getErrorMessage(payload: ApiErrorPayload | null, status: number): string {
  if (payload?.error?.message) {
    const fields = Object.values(payload.error.details?.fields ?? {});
    return [payload.error.message, ...fields].join(" ");
  }
  if (typeof payload?.detail === "string") return payload.detail;
  if (Array.isArray(payload?.detail)) return payload.detail.map((item) => item.msg ?? "Datos no válidos").join(". ");
  return `No se pudo completar la operación (HTTP ${status})`;
}

export async function apiRequest<T>(path: string, options: { method?: string; body?: unknown } = {}): Promise<T> {
  const token = session.getToken();
  const headers: Record<string, string> = {};
  if (token) headers.Authorization = `Bearer ${token}`;
  if (options.body !== undefined) headers["Content-Type"] = "application/json";

  let response: Response;
  try {
    response = await fetch(`${API_URL}${path}`, {
      method: options.method ?? "GET",
      headers,
      body: options.body === undefined ? undefined : JSON.stringify(options.body),
    });
  } catch {
    throw new Error("No se pudo conectar con la API.");
  }

  const payload: unknown = await response.json().catch(() => null);
  if (!response.ok) {
    if (response.status === 401 && token) window.dispatchEvent(new Event(SESSION_EXPIRED_EVENT));
    throw new Error(getErrorMessage(payload as ApiErrorPayload | null, response.status));
  }
  return payload as T;
}
