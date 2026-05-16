import type { TFunction } from "i18next";

export function translateApiError(error: unknown, t: TFunction, fallback?: string): string {
  if (!error) {
    return fallback ?? t("errors.fallback");
  }
  if (typeof error === "object" && error !== null) {
    const candidate = error as {
      code?: unknown;
      message?: unknown;
      error?: { code?: unknown; message?: unknown };
    };
    const directCode = typeof candidate.code === "string" ? candidate.code : null;
    const nestedCode =
      candidate.error && typeof candidate.error.code === "string"
        ? candidate.error.code
        : null;
    const code = directCode ?? nestedCode;
    if (code) {
      const key = `errors.${code}`;
      const translated = t(key);
      if (translated && translated !== key) {
        return translated;
      }
    }
    const message =
      (typeof candidate.message === "string" && candidate.message) ||
      (candidate.error && typeof candidate.error.message === "string"
        ? candidate.error.message
        : null);
    if (message) {
      return message;
    }
  }
  if (error instanceof Error && error.message) {
    return error.message;
  }
  if (typeof error === "string") {
    return error;
  }
  return fallback ?? t("common.errorFallback");
}
