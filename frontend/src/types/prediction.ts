export interface PredictionProbability {
  label: string;
  label_vi: string;
  probability: number;
}

export interface FeatureImpact {
  feature: string;
  display_name: string;
  value: unknown;
  impact: number;
}

export interface PredictionResult {
  prediction_id: string;
  student_id: string;
  survey_response_id?: string | null;
  model_version: string;
  feature_set_version: string;
  predicted_label: string;
  predicted_label_vi: string;
  confidence: number;
  probabilities: PredictionProbability[];
  warning_flags: string[];
  explanation: {
    positive: FeatureImpact[];
    negative: FeatureImpact[];
  };
  created_at: string;
}

export interface RecommendationPayload {
  predicted_label: string;
  confidence: number;
  has_warnings: boolean;
  warning_flags: string[];
  top_factor_keys: string[];
}

export interface RecommendationResult {
  prediction_id: string;
  recommendation: string;
  recommendation_payload?: RecommendationPayload | null;
}
