import { AlertTriangle, BarChart3, ClipboardList, GraduationCap } from "lucide-react";
import type { TFunction } from "i18next";
import { useTranslation } from "react-i18next";
import { getCareerLabel } from "../../constants/careerLabels";
import { getFeatureLabel } from "../../constants/featureLabels";
import { getOptionValueLabel } from "../../constants/optionValueLabels";
import type { PredictionResult, RecommendationPayload, RecommendationResult } from "../../types/prediction";

interface Props {
  prediction: PredictionResult;
  recommendation: RecommendationResult | null;
  onRecommend: () => void;
}

export function PredictionResultView({ prediction, recommendation, onRecommend }: Props) {
  const { t, i18n } = useTranslation();
  const headlineLabel = getCareerLabel(prediction.predicted_label, t, prediction.predicted_label_vi);
  const language = i18n.resolvedLanguage ?? "vi";
  return (
    <div className="result-layout">
      <section className="result-summary">
        <div className="eyebrow">{t("prediction.eyebrow")}</div>
        <h2>{t("prediction.leaningTowards", { label: headlineLabel })}</h2>
        <div className="confidence">
          <span>{Math.round(prediction.confidence * 100)}%</span>
          <small>{t("prediction.confidence")}</small>
        </div>
        {prediction.warning_flags.length > 0 && (
          <div className="warning">
            <AlertTriangle size={18} />
            {t("prediction.warningReview")}
          </div>
        )}
        <button type="button" onClick={onRecommend}>
          <GraduationCap size={18} />
          {t("prediction.createRecommendation")}
        </button>
      </section>

      <section className="panel result-probability">
        <h3>
          <BarChart3 size={18} />
          {t("prediction.probabilityTitle")}
        </h3>
        <div className="prob-list">
          {prediction.probabilities.map((item) => (
            <div className="prob-row" key={item.label}>
              <div>
                <strong>{getCareerLabel(item.label, t, item.label_vi)}</strong>
                <span>{Math.round(item.probability * 1000) / 10}%</span>
              </div>
              <div className="prob-track">
                <div className="prob-fill" style={{ width: `${item.probability * 100}%` }} />
              </div>
            </div>
          ))}
        </div>
      </section>

      <section className="panel result-impact">
        <h3>
          <ClipboardList size={18} />
          {t("prediction.impactTitle")}
        </h3>
        <div className="impact-grid">
          <ImpactList title={t("prediction.impactPositiveTitle")} items={prediction.explanation.positive} />
          <ImpactList title={t("prediction.impactNegativeTitle")} items={prediction.explanation.negative} />
        </div>
      </section>

      {recommendation && (
        <section className="panel recommendation">
          <h3>{t("prediction.recommendationTitle")}</h3>
          <RecommendationBody recommendation={recommendation} t={t} language={language} />
        </section>
      )}
    </div>
  );
}

function RecommendationBody({
  recommendation,
  t,
  language,
}: {
  recommendation: RecommendationResult;
  t: TFunction;
  language: string;
}) {
  const payload = recommendation.recommendation_payload;
  if (!payload) {
    return <p>{recommendation.recommendation}</p>;
  }
  const paragraphs = buildRationaleParagraphs(payload, t, language);
  return (
    <>
      {paragraphs.map((paragraph, index) => (
        <p key={index}>{paragraph}</p>
      ))}
    </>
  );
}

function buildRationaleParagraphs(
  payload: RecommendationPayload,
  t: TFunction,
  language: string,
): string[] {
  const paragraphs: string[] = [];
  if (payload.has_warnings) {
    paragraphs.push(t("prediction.rationale.warnings"));
  }
  const careerLabel = getCareerLabel(payload.predicted_label, t, payload.predicted_label);
  const confidence = (payload.confidence * 100).toFixed(1);
  paragraphs.push(t("prediction.rationale.leaning", { label: careerLabel, confidence }));

  const pathsKey = `prediction.careerPaths.${payload.predicted_label}`;
  let paths = t(pathsKey);
  if (!paths || paths === pathsKey) {
    paths = t("prediction.careerPaths.fallback");
  }
  paragraphs.push(t("prediction.rationale.paths", { paths }));

  if (payload.top_factor_keys.length > 0) {
    const factors = payload.top_factor_keys
      .map((key) => getFeatureLabel(key, key, language))
      .join(", ");
    paragraphs.push(t("prediction.rationale.factors", { factors }));
  } else {
    paragraphs.push(t("prediction.rationale.factorsEmpty"));
  }

  paragraphs.push(t("prediction.rationale.footer"));
  return paragraphs;
}

function ImpactList({
  title,
  items,
}: {
  title: string;
  items: PredictionResult["explanation"]["positive"];
}) {
  const { i18n } = useTranslation();
  const language = i18n.resolvedLanguage ?? "vi";
  return (
    <div>
      <h4>{title}</h4>
      <ul className="impact-list">
        {items.map((item) => (
          <li key={item.feature}>
            <span>{getFeatureLabel(item.feature, item.display_name, language)}</span>
            <small>
              {getOptionValueLabel(item.value, language)} · {item.impact > 0 ? "+" : ""}
              {item.impact}
            </small>
          </li>
        ))}
      </ul>
    </div>
  );
}
