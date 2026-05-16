import type { ApiError } from "../types/api";

const API_URL = import.meta.env.VITE_API_URL ?? "http://127.0.0.1:8000/api/v1";
const LANG_STORAGE_KEY = "hxaib_lang";

function getActiveLanguage(): string {
  try {
    const stored = localStorage.getItem(LANG_STORAGE_KEY);
    if (stored === "vi" || stored === "en") {
      return stored;
    }
  } catch {
    // ignore, fall back to default
  }
  return "vi";
}

export function getAccessToken(): string | null {
  return localStorage.getItem("access_token");
}

export function setAccessToken(token: string): void {
  localStorage.setItem("access_token", token);
}

export function clearAccessToken(): void {
  localStorage.removeItem("access_token");
}

export async function apiRequest<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getAccessToken();
  const language = getActiveLanguage();
  const acceptLanguage = language === "en" ? "en,vi;q=0.8" : "vi,en;q=0.8";
  const response = await fetch(`${API_URL}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      "Accept-Language": acceptLanguage,
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...options.headers,
    },
  });

  if (!response.ok) {
    let payload: ApiError | undefined;
    try {
      payload = (await response.json()) as ApiError;
    } catch {
      payload = undefined;
    }
    throw payload ?? { error: { code: "HTTP_ERROR", message: response.statusText, details: {} } };
  }

  const payload = (await response.json()) as T;
  return repairVietnameseText(payload) as T;
}

function repairVietnameseText(value: unknown): unknown {
  if (typeof value === "string") {
    return repairString(value);
  }
  if (Array.isArray(value)) {
    return value.map((item) => repairVietnameseText(item));
  }
  if (value && typeof value === "object") {
    return Object.fromEntries(
      Object.entries(value as Record<string, unknown>).map(([key, item]) => [key, repairVietnameseText(item)]),
    );
  }
  return value;
}

function repairString(value: string): string {
  if (!/(Ã|Â|áº|á»)/.test(value)) {
    return value;
  }

  try {
    const bytes = Uint8Array.from(value, (char) => char.charCodeAt(0) & 0xff);
    const repaired = new TextDecoder("utf-8", { fatal: true }).decode(bytes);
    return repaired.includes("\uFFFD") ? value : repaired;
  } catch {
    return value;
  }
}
