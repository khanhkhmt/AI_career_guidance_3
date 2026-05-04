import { apiRequest } from "./client";
import type { SurveyTemplate } from "../types/survey";

export function getActiveSurveyTemplate(): Promise<SurveyTemplate> {
  return apiRequest<SurveyTemplate>("/survey-templates/active");
}
