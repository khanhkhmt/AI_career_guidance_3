import { apiRequest } from "./client";
import type { PredictionResult } from "../types/prediction";

export interface Student {
  id: string;
  student_code?: string | null;
  full_name: string;
  school_name?: string | null;
  class_name?: string | null;
  profile_data: Record<string, unknown>;
}

export function listStudents(): Promise<Student[]> {
  return apiRequest<Student[]>("/students");
}

export function listStudentPredictions(studentId: string): Promise<PredictionResult[]> {
  return apiRequest<PredictionResult[]>(`/students/${studentId}/predictions`);
}
