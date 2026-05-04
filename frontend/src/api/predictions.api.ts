import { apiRequest } from "./client";
import type { PredictionResult, RecommendationResult } from "../types/prediction";

export function createPrediction(features: Record<string, unknown>, featureSetVersion: string): Promise<PredictionResult> {
  return apiRequest<PredictionResult>("/predictions", {
    method: "POST",
    body: JSON.stringify({ feature_set_version: featureSetVersion, features }),
  });
}

export function createRecommendation(predictionId: string): Promise<RecommendationResult> {
  return apiRequest<RecommendationResult>("/recommendations", {
    method: "POST",
    body: JSON.stringify({ prediction_id: predictionId }),
  });
}
