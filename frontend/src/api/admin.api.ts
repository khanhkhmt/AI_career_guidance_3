import { apiRequest } from "./client";

export interface ModelVersion {
  id: string;
  version: string;
  feature_set_version: string;
  artifact_uri: string;
  metrics: Record<string, unknown>;
  config: Record<string, unknown>;
  is_active: boolean;
}

export interface ChartDatum {
  label: string;
  count: number;
  bucket?: string;
}

export interface AdminStatistics {
  total_students: number;
  total_predictions: number;
  average_confidence: number;
  low_confidence_count: number;
  warning_count: number;
  label_distribution: ChartDatum[];
  confidence_buckets: ChartDatum[];
  warning_distribution: ChartDatum[];
}

export function listModelVersions(): Promise<ModelVersion[]> {
  return apiRequest<ModelVersion[]>("/admin/model-versions");
}

export function getAdminStatistics(): Promise<AdminStatistics> {
  return apiRequest<AdminStatistics>("/admin/statistics");
}
