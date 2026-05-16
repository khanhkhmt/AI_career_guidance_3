const FEATURE_LABEL_EN: Record<string, string> = {
  Q11P1_cat_most_successful_occ_from_guidance: "Most successful occupation from guidance",
  Q5P1_cat_gender: "Gender",
  Q6P2O1_cat_engineering_technology_interest: "Engineering & technology interest",
  Q3P2O1_cat_visit_continuing_education_center_freq: "Frequency of visiting a continuing education center",
  Q11P2O2_cat_continue_current_job: "Likelihood of continuing current job",
  Q3P2O6_cat_visit_job_introduction_center_freq: "Frequency of visiting a job introduction center",
  Q17P1_cat_favorite_subject_grade_9: "Favorite subject in grade 9",
  Q3P2O3_cat_visit_industrial_enterprise_freq: "Frequency of visiting an industrial enterprise",
  Q3P2O4_cat_visit_technical_orientation_center_freq: "Frequency of visiting a technical orientation center",
  Q18P1_cat_least_favorite_subject_grade_9: "Least favorite subject in grade 9",
  Q10P1_cat_job_changed: "Whether the current job has changed",
  Q3P2O7_cat_visit_traditional_craft_village_freq: "Frequency of visiting a traditional craft village",
  Q6P2O4_cat_social_service_interest: "Social service interest",
  Q10P2O2_cat_fit_ability: "Fit with personal abilities",
  Q3P2O5_cat_visit_university_facility_freq: "Frequency of visiting a university facility",
  Q6P2O5_cat_management_business_interest: "Management & business interest",
  Q2P2O3_cat_career_guidance_extracurricular_freq: "Frequency of career guidance extracurriculars",
  Q12P2O11_cat_interest_in_current_job: "Interest in current job",
  Q6P2O6_cat_clerical_office_interest: "Clerical/office interest",
  Q3P2O8_cat_visit_other_facility_freq: "Frequency of visiting other facilities",
  Q15P1_cat_best_subject_grade_9: "Best subject in grade 9",
  Q4P2O8_cat_campus_and_vocational_school_visit: "Campus and vocational school visit",
  Q7P2O11_cat_skill_listening: "Listening skill",
  Q11P2O3_cat_recommend_field_to_juniors: "Recommend field to juniors",
  Q2P2O6_career_guidance_counseling_freq: "Career guidance counseling frequency",
  Q7P2O18_cat_skill_detail_precision: "Detail & precision skill",
  Q7P2O12_cat_skill_presentation: "Presentation skill",
  Q7P2O1_cat_skill_dexterity: "Manual dexterity skill",
  Q12P2O14_cat_work_with_enthusiasm: "Working with enthusiasm",
  Q7P2O2_cat_skill_creativity: "Creativity skill",
  Q16P1_cat_worst_subject_grade_9: "Worst subject in grade 9",
  Q12P2O12_cat_job_meaningfulness: "Sense of meaning in the job",
  Q2P2O5_career_guidance_field_trip_freq: "Career guidance field-trip frequency",
  Q3P2O2_cat_visit_vocational_training_center_freq: "Frequency of visiting a vocational training center",
  Q12P2O7_cat_career_built_from_own_ability: "Career built from one's own ability",
  Q12P1_cat_parent_occ: "Parents' occupation",
  Q5P2O1_cat_knowledge_skill_understanding_influence: "Knowledge & skill understanding influence",
  Q7P2O6_cat_skill_writing: "Writing skill",
  Q5P2O19_cat_work_environment_fit_influence: "Work-environment fit influence",
  Q7P2O10_cat_skill_speaking: "Speaking skill",
  Q2P2O1_cat_career_guidance_basic_science_freq: "Career guidance basic-science frequency",
  Q12P2O4_cat_future_specialization_expandable: "Future specialization expandable",
  Q10P2O15_cat_high_income_potential: "High income potential",
  Q7P2O5_cat_skill_analysis: "Analytical skill",
  Q7P2O16_cat_skill_resilience_risk: "Resilience & risk tolerance",
};

export function getFeatureLabel(
  featureKey: string | undefined | null,
  displayName: string | undefined | null,
  language: string,
): string {
  if (!featureKey && !displayName) {
    return "";
  }
  if (language === "en" && featureKey) {
    const mapped = FEATURE_LABEL_EN[featureKey];
    if (mapped) {
      return mapped;
    }
  }
  return displayName ?? featureKey ?? "";
}
