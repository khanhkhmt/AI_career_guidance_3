import { useTranslation } from "react-i18next";
import { Globe } from "lucide-react";

import { SUPPORTED_LANGUAGES, type SupportedLanguage } from "../i18n";

type Props = {
  className?: string;
};

export function LanguageSwitcher({ className }: Props) {
  const { i18n, t } = useTranslation();
  const current = (SUPPORTED_LANGUAGES.includes(i18n.resolvedLanguage as SupportedLanguage)
    ? (i18n.resolvedLanguage as SupportedLanguage)
    : "vi") as SupportedLanguage;

  const handleChange = (lang: SupportedLanguage) => {
    if (lang === current) {
      return;
    }
    void i18n.changeLanguage(lang);
  };

  return (
    <div
      className={`language-switcher${className ? ` ${className}` : ""}`}
      role="group"
      aria-label={t("common.language")}
    >
      <Globe size={14} aria-hidden="true" />
      <button
        type="button"
        className={`language-option${current === "vi" ? " is-active" : ""}`}
        aria-pressed={current === "vi"}
        onClick={() => handleChange("vi")}
        title={t("common.languageVietnamese")}
      >
        {t("common.languageShortVI")}
      </button>
      <span aria-hidden="true" className="language-divider">
        |
      </span>
      <button
        type="button"
        className={`language-option${current === "en" ? " is-active" : ""}`}
        aria-pressed={current === "en"}
        onClick={() => handleChange("en")}
        title={t("common.languageEnglish")}
      >
        {t("common.languageShortEN")}
      </button>
    </div>
  );
}

export default LanguageSwitcher;
