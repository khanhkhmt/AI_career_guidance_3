import { AlertTriangle, BarChart3, ClipboardList, GraduationCap } from "lucide-react";
import type { PredictionResult, RecommendationResult } from "../../types/prediction";

interface Props {
  prediction: PredictionResult;
  recommendation: RecommendationResult | null;
  onRecommend: () => void;
}

export function PredictionResultView({ prediction, recommendation, onRecommend }: Props) {
  return (
    <div className="result-layout">
      <section className="result-summary">
        <div className="eyebrow">Kết quả dự đoán</div>
        <h2>Mô hình đang nghiêng về {prediction.predicted_label_vi}</h2>
        <div className="confidence">
          <span>{Math.round(prediction.confidence * 100)}%</span>
          <small>độ tin cậy</small>
        </div>
        {prediction.warning_flags.length > 0 && (
          <div className="warning">
            <AlertTriangle size={18} />
            Kết quả cần được trao đổi thêm với cố vấn vì độ tin cậy hoặc khoảng cách top-2 chưa rõ.
          </div>
        )}
        <button type="button" onClick={onRecommend}>
          <GraduationCap size={18} />
          Tạo gợi ý học tập
        </button>
      </section>

      <section className="panel result-probability">
        <h3>
          <BarChart3 size={18} />
          Xác suất theo nhóm ngành
        </h3>
        <div className="prob-list">
          {prediction.probabilities.map((item) => (
            <div className="prob-row" key={item.label}>
              <div>
                <strong>{item.label_vi}</strong>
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
          Yếu tố ảnh hưởng
        </h3>
        <div className="impact-grid">
          <ImpactList title="Làm mô hình nghiêng về nhóm này" items={prediction.explanation.positive} />
          <ImpactList title="Cần kiểm tra thêm" items={prediction.explanation.negative} />
        </div>
      </section>

      {recommendation && (
        <section className="panel recommendation">
          <h3>Gợi ý học tập và trao đổi tư vấn</h3>
          <p>{recommendation.recommendation}</p>
        </section>
      )}
    </div>
  );
}

function ImpactList({
  title,
  items,
}: {
  title: string;
  items: PredictionResult["explanation"]["positive"];
}) {
  return (
    <div>
      <h4>{title}</h4>
      <ul className="impact-list">
        {items.map((item) => (
          <li key={item.feature}>
            <span>{item.display_name}</span>
            <small>
              {String(item.value)} · {item.impact > 0 ? "+" : ""}
              {item.impact}
            </small>
          </li>
        ))}
      </ul>
    </div>
  );
}
