import { ChevronLeft, ChevronRight, Save, Send } from "lucide-react";
import type { CSSProperties, FormEvent } from "react";
import { useMemo, useState } from "react";
import type { SurveyField, SurveyTemplate } from "../../types/survey";

const FREQUENCY_OPTIONS = ["Chưa bao giờ", "Hiếm khi", "Thỉnh thoảng", "Thường xuyên", "Rất thường xuyên"];

interface SurveyWizardProps {
  template: SurveyTemplate;
  values: Record<string, unknown>;
  submitting: boolean;
  onChange: (name: string, value: unknown) => void;
  onSubmit: () => void;
}

export function SurveyWizard({ template, values, submitting, onChange, onSubmit }: SurveyWizardProps) {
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
      setValidationMessage(`Cần hoàn tất ${allMissing.length} mục bắt buộc trước khi xem kết quả.`);
      return;
    }
    setValidationMessage(null);
    onSubmit();
  }

  function goNext() {
    if (currentMissing.length > 0) {
      setValidationMessage(`Phần này còn ${currentMissing.length} mục cần nhập.`);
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
          <div className="eyebrow">Nhập dữ liệu định hướng</div>
          <h2>Hoàn tất từng nhóm câu hỏi</h2>
          <p>Điền theo từng phần, lưu nháp khi cần và bấm xem kết quả ở bước cuối.</p>
        </div>
        <div className="survey-score">
          <strong>{progress}%</strong>
          <span>{completedSections}/{template.sections.length} phần</span>
          <div className="progress-track">
            <div className="progress-fill" style={{ width: `${progress}%` }} />
          </div>
        </div>
      </div>

      <div className="survey-shell">
        <aside className="survey-stepper" aria-label="Các phần khảo sát">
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
                <small>{sectionDone ? "Đã nhập" : `${section.fields.length} mục`}</small>
              </button>
            );
          })}
        </aside>

        <section className="panel survey-section-card">
          <div className="section-heading">
            <div>
              <div className="eyebrow">
                Phần {activeSectionIndex + 1}/{template.sections.length}
              </div>
              <h3>{activeSection.title}</h3>
              {activeSection.description && <p>{activeSection.description}</p>}
            </div>
            <span>{sectionFields.length - currentMissing.length}/{sectionFields.length} mục</span>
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
          Lưu nháp
        </button>
        <button type="button" className="secondary" onClick={goPrevious} disabled={isFirstSection || submitting}>
          <ChevronLeft size={18} />
          Quay lại
        </button>
        {isLastSection ? (
          <button type="submit" disabled={submitting}>
            <Send size={18} />
            {submitting ? "Đang tạo kết quả" : "Xem kết quả dự đoán"}
          </button>
        ) : (
          <button type="button" onClick={goNext} disabled={submitting}>
            Tiếp tục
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
  if (field.type === "scale_1_5") {
    const labels = field.options.length === 5 ? field.options : ["1", "2", "3", "4", "5"];
    const numericValue = Number(value || 3);
    return (
      <div className="field score-field">
        <div className="field-title">
          <span>{field.label}</span>
          {field.required && <small>Bắt buộc</small>}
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
          <small>{labels[0]}</small>
          <small>{labels[4]}</small>
        </div>
      </div>
    );
  }

  if (field.type === "single_select") {
    if (isFrequencyField(field)) {
      const frequencyOptions = field.options.length === FREQUENCY_OPTIONS.length ? field.options : FREQUENCY_OPTIONS;
      const selectedValue = String(value ?? "");
      const selectedIndex = frequencyOptions.indexOf(selectedValue);
      const sliderIndex = Math.max(selectedIndex, 0);
      const sliderProgress = `${(sliderIndex / (frequencyOptions.length - 1)) * 100}%`;
      const sliderStyle = { "--frequency-progress": selectedIndex >= 0 ? sliderProgress : "0%" } as CSSProperties;
      return (
        <div className="field frequency-field">
          <div className="frequency-slider-control" style={sliderStyle}>
            <div className="frequency-current">
              <span>{selectedIndex >= 0 ? selectedValue : "Chọn tần suất"}</span>
              <strong>{selectedIndex >= 0 ? `${selectedIndex + 1}/5` : "--"}</strong>
            </div>
            <input
              type="range"
              min="0"
              max={frequencyOptions.length - 1}
              step="1"
              value={sliderIndex}
              onChange={(event) => onChange(frequencyOptions[Number(event.target.value)])}
              aria-label={field.label}
              aria-valuetext={selectedIndex >= 0 ? selectedValue : "Chưa chọn"}
            />
            <div className="frequency-ticks">
              {frequencyOptions.map((option, index) => (
                <button
                  type="button"
                  className={index === selectedIndex ? "frequency-tick active" : "frequency-tick"}
                  key={option}
                  onClick={() => onChange(option)}
                  aria-label={`Chọn ${option}`}
                  tabIndex={-1}
                >
                  <span>{index + 1}</span>
                </button>
              ))}
            </div>
            <div className="frequency-edge-labels">
              <small>{frequencyOptions[0]}</small>
              <small>{frequencyOptions[frequencyOptions.length - 1]}</small>
            </div>
          </div>
          <div className="field-title frequency-question-title">
            <span>{field.label}</span>
            {field.required && <small>Bắt buộc</small>}
          </div>
        </div>
      );
    }

    return (
      <label className="field">
        <span className="field-title">
          <span>{field.label}</span>
          {field.required && <small>Bắt buộc</small>}
        </span>
        <select value={String(value ?? "")} onChange={(event) => onChange(event.target.value)} required={field.required}>
          <option value="">Chọn một giá trị</option>
          {field.options.map((option) => (
            <option value={option} key={option}>
              {option}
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
        {field.required && <small>Bắt buộc</small>}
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
