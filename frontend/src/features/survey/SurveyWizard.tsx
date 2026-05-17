import { ChevronLeft, ChevronRight, Save, Send } from "lucide-react";
import type { CSSProperties, FormEvent } from "react";
import { useMemo, useState } from "react";
import { useTranslation } from "react-i18next";
import type { SurveyField, SurveyTemplate } from "../../types/survey";

interface SurveyWizardProps {
  template: SurveyTemplate;
  values: Record<string, unknown>;
  submitting: boolean;
  onChange: (name: string, value: unknown) => void;
  onSubmit: () => void;
}

export function SurveyWizard({ template, values, submitting, onChange, onSubmit }: SurveyWizardProps) {
  const { t } = useTranslation();
  const [activeSectionIndex, setActiveSectionIndex] = useState(0);
  const [validationMessage, setValidationMessage] = useState<string | null>(null);

  const fields = useMemo(() => template.sections.flatMap((section) => section.fields), [template.sections]);
  const activeSection = template.sections[activeSectionIndex] ?? template.sections[0];
  const isFirstSection = activeSectionIndex === 0;
  const isLastSection = activeSectionIndex === template.sections.length - 1;
  const sectionFields = activeSection?.fields ?? [];
  const currentMissing = sectionFields.filter((field) => field.required && isEmptyValue(values[field.name]));
  const allMissing = fields.filter((field) => field.required && isEmptyValue(values[field.name]));

  function handleSubmit(event: FormEvent) {
    event.preventDefault();
    if (allMissing.length > 0) {
      const missingSectionIndex = template.sections.findIndex((section) =>
        section.fields.some((field) => field.required && isEmptyValue(values[field.name])),
      );
      setActiveSectionIndex(Math.max(missingSectionIndex, 0));
      setValidationMessage(t("survey.validationOverall", { count: allMissing.length }));
      return;
    }
    setValidationMessage(null);
    onSubmit();
  }

  function goNext() {
    if (currentMissing.length > 0) {
      setValidationMessage(t("survey.validationSection", { count: currentMissing.length }));
      return;
    }
    setValidationMessage(null);
    setActiveSectionIndex((current) => Math.min(current + 1, template.sections.length - 1));
  }

  function goPrevious() {
    setValidationMessage(null);
    setActiveSectionIndex((current) => Math.max(current - 1, 0));
  }

  const totalFields = fields.length;
  const completedFields = fields.filter((field) => !isEmptyValue(values[field.name])).length;
  const completedSections = template.sections.filter((section) => section.fields.every((field) => !isEmptyValue(values[field.name]))).length;
  const progress = Math.round((completedFields / Math.max(totalFields, 1)) * 100);

  return (
    <form className="survey" onSubmit={handleSubmit}>
      <div className="survey-hero">
        <div>
          <div className="eyebrow">{t("survey.eyebrow")}</div>
          <h2>{t("survey.title")}</h2>
          <p>{t("survey.description")}</p>
        </div>
        <div className="survey-score">
          <strong>{progress}%</strong>
          <span>{t("survey.progressSections", { done: completedSections, total: template.sections.length })}</span>
          <div className="progress-track">
            <div className="progress-fill" style={{ width: `${progress}%` }} />
          </div>
        </div>
      </div>

      <div className="survey-shell">
        <aside className="survey-stepper" aria-label={t("survey.stepperAria")}>
          {template.sections.map((section, index) => {
            const sectionDone = section.fields.every((field) => !isEmptyValue(values[field.name]));
            return (
              <button
                type="button"
                className={index === activeSectionIndex ? "stepper-item active" : "stepper-item"}
                key={section.title}
                onClick={() => {
                  setValidationMessage(null);
                  setActiveSectionIndex(index);
                }}
              >
                <span>{index + 1}</span>
                <strong>{section.title}</strong>
                <small>
                  {sectionDone
                    ? t("survey.stepperFilled")
                    : t("survey.stepperItems", { count: section.fields.length })}
                </small>
              </button>
            );
          })}
        </aside>

        <section className="panel survey-section-card">
          <div className="section-heading">
            <div>
              <div className="eyebrow">
                {t("survey.sectionIndicator", { current: activeSectionIndex + 1, total: template.sections.length })}
              </div>
              <h3>{activeSection.title}</h3>
              {activeSection.description && <p>{activeSection.description}</p>}
            </div>
            <span>
              {t("survey.fieldsProgress", { done: sectionFields.length - currentMissing.length, total: sectionFields.length })}
            </span>
          </div>

          {validationMessage && <div className="warning survey-warning">{validationMessage}</div>}

          <div className="field-grid survey-field-grid">
            {sectionFields.map((field) => (
              <SurveyFieldRenderer
                field={field}
                value={values[field.name]}
                key={field.name}
                onChange={(value) => {
                  setValidationMessage(null);
                  onChange(field.name, value);
                }}
              />
            ))}
          </div>
        </section>
      </div>

      <div className="actions">
        <button type="button" className="secondary" onClick={() => localStorage.setItem("survey_draft", JSON.stringify(values))}>
          <Save size={18} />
          {t("survey.saveDraft")}
        </button>
        <button type="button" className="secondary" onClick={goPrevious} disabled={isFirstSection || submitting}>
          <ChevronLeft size={18} />
          {t("survey.back")}
        </button>
        {isLastSection ? (
          <button type="submit" disabled={submitting}>
            <Send size={18} />
            {submitting ? t("survey.submitLoading") : t("survey.submit")}
          </button>
        ) : (
          <button type="button" onClick={goNext} disabled={submitting}>
            {t("survey.next")}
            <ChevronRight size={18} />
          </button>
        )}
      </div>
    </form>
  );
}

function SurveyFieldRenderer({
  field,
  value,
  onChange,
}: {
  field: SurveyField;
  value: unknown;
  onChange: (value: unknown) => void;
}) {
  const { t } = useTranslation();
  if (field.type === "scale_1_5") {
    const scaleLabels = field.options.length === 5
      ? field.options.map((option) => option.label)
      : ["1", "2", "3", "4", "5"];
    const numericValue = Number(value || 3);
    return (
      <div className="field score-field">
        <div className="field-title">
          <span>{field.label}</span>
          {field.required && <small>{t("survey.required")}</small>}
        </div>
        <div className="score-options" role="radiogroup" aria-label={field.label}>
          {[1, 2, 3, 4, 5].map((score) => (
            <button
              type="button"
              className={numericValue === score ? "score-button active" : "score-button"}
              data-score={score}
              key={score}
              onClick={() => onChange(score)}
              aria-pressed={numericValue === score}
            >
              {score}
            </button>
          ))}
        </div>
        <div className="scale-labels">
          <small>{scaleLabels[0]}</small>
          <small>{scaleLabels[4]}</small>
        </div>
      </div>
    );
  }

  if (field.type === "single_select") {
    const options = field.options;
    if (isFrequencyField(field)) {
      const selectedValue = String(value ?? "");
      const selectedIndex = options.findIndex((option) => option.value === selectedValue);
      const sliderMax = Math.max(options.length - 1, 1);
      const sliderIndex = Math.max(selectedIndex, 0);
      const sliderProgress = `${(sliderIndex / sliderMax) * 100}%`;
      const sliderStyle = { "--frequency-progress": selectedIndex >= 0 ? sliderProgress : "0%" } as CSSProperties;
      const selectedDisplay = selectedIndex >= 0 ? options[selectedIndex].label : t("survey.frequencyPlaceholder");
      const firstLabel = options[0]?.label ?? "";
      const lastLabel = options[options.length - 1]?.label ?? "";
      return (
        <div className="field frequency-field">
          <div className="frequency-slider-control" style={sliderStyle}>
            <div className="frequency-current">
              <span>{selectedDisplay}</span>
              <strong>{selectedIndex >= 0 ? t("survey.frequencyIndicator", { index: selectedIndex + 1 }) : "--"}</strong>
            </div>
            <input
              type="range"
              min="0"
              max={sliderMax}
              step="1"
              value={sliderIndex}
              onChange={(event) => onChange(options[Number(event.target.value)]?.value ?? "")}
              aria-label={field.label}
              aria-valuetext={selectedIndex >= 0 ? selectedDisplay : t("survey.frequencyNotSelected")}
            />
            <div className="frequency-ticks">
              {options.map((option, index) => (
                <button
                  type="button"
                  className={index === selectedIndex ? "frequency-tick active" : "frequency-tick"}
                  key={option.value}
                  onClick={() => onChange(option.value)}
                  aria-label={t("survey.frequencyOptionAria", { option: option.label })}
                  tabIndex={-1}
                >
                  <span>{index + 1}</span>
                </button>
              ))}
            </div>
            <div className="frequency-edge-labels">
              <small>{firstLabel}</small>
              <small>{lastLabel}</small>
            </div>
          </div>
          <div className="field-title frequency-question-title">
            <span>{field.label}</span>
            {field.required && <small>{t("survey.required")}</small>}
          </div>
        </div>
      );
    }

    return (
      <label className="field">
        <span className="field-title">
          <span>{field.label}</span>
          {field.required && <small>{t("survey.required")}</small>}
        </span>
        <select value={String(value ?? "")} onChange={(event) => onChange(event.target.value)} required={field.required}>
          <option value="">{t("survey.selectValue")}</option>
          {options.map((option) => (
            <option value={option.value} key={option.value}>
              {option.label}
            </option>
          ))}
        </select>
      </label>
    );
  }

  return (
    <label className="field">
      <span className="field-title">
        <span>{field.label}</span>
        {field.required && <small>{t("survey.required")}</small>}
      </span>
      <input value={String(value ?? "")} onChange={(event) => onChange(event.target.value)} required={field.required} />
    </label>
  );
}

function isEmptyValue(value: unknown): boolean {
  return value === "" || value === undefined || value === null;
}

function isFrequencyField(field: SurveyField): boolean {
  return field.name.toLowerCase().includes("freq");
}
