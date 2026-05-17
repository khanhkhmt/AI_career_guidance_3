export type SurveyFieldType = "single_select" | "scale_1_5" | "text";

export interface SurveyFieldOption {
  value: string;
  label: string;
}

export interface SurveyField {
  name: string;
  label: string;
  type: SurveyFieldType;
  required: boolean;
  options: SurveyFieldOption[];
  description?: string | null;
}

export interface SurveySection {
  title: string;
  description?: string | null;
  fields: SurveyField[];
}

export interface SurveyTemplate {
  template_id: string;
  feature_set_version: string;
  model_version: string;
  sections: SurveySection[];
}
