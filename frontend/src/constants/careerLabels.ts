import type { TFunction } from "i18next";

export const CAREER_CODES = [
  "engineering_technology",
  "social",
  "management",
  "clerical_office",
  "art_creative",
  "research_science",
] as const;

export type CareerCode = (typeof CAREER_CODES)[number];

export function getCareerLabel(code: string | undefined | null, t: TFunction, fallback?: string): string {
  if (!code) {
    return fallback ?? "";
  }
  const key = `career.${code}`;
  const translated = t(key);
  if (translated && translated !== key) {
    return translated;
  }
  return fallback ?? code;
}
