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

const VI_DISPLAY_NAME_TO_CODE: Record<string, CareerCode> = {
  "kĩ thuật, công nghệ": "engineering_technology",
  "kỹ thuật, công nghệ": "engineering_technology",
  "kĩ thuật & công nghệ": "engineering_technology",
  "kỹ thuật & công nghệ": "engineering_technology",
  "xã hội": "social",
  "quản lý": "management",
  "nghiệp vụ văn phòng": "clerical_office",
  "nghiệp vụ": "clerical_office",
  "nghệ thuật, sáng tạo": "art_creative",
  "nghệ thuật & sáng tạo": "art_creative",
  "nghiên cứu, khoa học": "research_science",
  "nghiên cứu & khoa học": "research_science",
};

function resolveCareerCode(input: string): string {
  const normalized = input.trim().toLowerCase();
  return VI_DISPLAY_NAME_TO_CODE[normalized] ?? input;
}

export function getCareerLabel(code: string | undefined | null, t: TFunction, fallback?: string): string {
  if (!code) {
    return fallback ?? "";
  }
  const resolved = resolveCareerCode(code);
  const key = `career.${resolved}`;
  const translated = t(key);
  if (translated && translated !== key) {
    return translated;
  }
  return fallback ?? code;
}
