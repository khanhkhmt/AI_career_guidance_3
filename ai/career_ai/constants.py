from __future__ import annotations

TARGET_COLUMN = "label_current_occ"

MODEL_LABELS = {
    "engineering_technology": "Kĩ thuật, công nghệ",
    "art_creative": "Nghệ thuật",
    "research_science": "Nghiên cứu",
    "social": "Xã hội",
    "management": "Quản lý",
    "clerical_office": "Nghiệp vụ",
}

RAW_LABEL_TO_CODE = {
    "Kĩ thuật, công nghệ (như kiến trúc, xây dựng, cơ khí, điện tử, địa chất, nông nghiệp, thủ công…)": "engineering_technology",
    "Nghệ thuật (viết văn, đạo diễn, dẫn chương trình, diễn viên, họa sĩ,…)": "art_creative",
    "Nghiên cứu (như toán học, tâm lí học, xã hội học, Khoa học tự nhiên,…)": "research_science",
    "Xã hội (giáo viên, huấn luyện viên, hoạt động công tác xã hội…)": "social",
    "Quản lý (tiếp thị, bán hàng, quản trị kinh doanh, cảnh sát, thanh tra,…)": "management",
    "Nghiệp vụ (như thư kí, kiểm toán, kế toán, hành chính văn phòng…)": "clerical_office",
}

FOUR_CLASS_LABEL_ORDER = [
    "engineering_technology",
    "social",
    "management",
    "clerical_office",
]

SIX_CLASS_LABEL_ORDER = [
    "engineering_technology",
    "art_creative",
    "research_science",
    "social",
    "management",
    "clerical_office",
]

HIGH_MISSING_OR_OPTIONAL_DROP_COLUMNS = [
    "Q10aP1_cat_job_changed_reason",
    "Q1dP2_cat_current_job_related_to_voc_training",
    "Q1cP2_cat_voc_certificate_grade",
    "Q1eP2_voc_skill_in_life",
    "Q1aP2_cat_voc_field_in_secondary_school",
]

# Kept out because the notebook removed them and they can leak current/future state
# or are not reliable for student-oriented early guidance.
LEAKAGE_OR_UNSTABLE_DROP_COLUMNS = [
    "Q8aP1_cat_post_education_occ",
    "Q7P1_age",
]

NOTEBOOK_54_FEATURES = [
    "Q11P1_cat_most_successful_occ_from_guidance",
    "Q5P1_cat_gender",
    "Q6P2O1_cat_engineering_technology_interest",
    "Q3P2O1_cat_visit_continuing_education_center_freq",
    "Q11P2O2_cat_continue_current_job",
    "Q3P2O6_cat_visit_job_introduction_center_freq",
    "Q17P1_cat_favorite_subject_grade_9",
    "Q3P2O3_cat_visit_industrial_enterprise_freq",
    "Q3P2O4_cat_visit_technical_orientation_center_freq",
    "Q18P1_cat_least_favorite_subject_grade_9",
    "Q10P1_cat_job_changed",
    "Q3P2O7_cat_visit_traditional_craft_village_freq",
    "Q6P2O4_cat_social_service_interest",
    "Q10P2O2_cat_fit_ability",
    "Q3P2O5_cat_visit_university_facility_freq",
    "Q6P2O5_cat_management_business_interest",
    "Q2P2O3_cat_career_guidance_extracurricular_freq",
    "Q12P2O11_cat_interest_in_current_job",
    "Q6P2O6_cat_clerical_office_interest",
    "Q3P2O8_cat_visit_other_facility_freq",
    "Q15P1_cat_best_subject_grade_9",
    "Q4P2O8_cat_campus_and_vocational_school_visit",
    "Q7P2O11_cat_skill_listening",
    "Q11P2O3_cat_recommend_field_to_juniors",
    "Q2P2O6_career_guidance_counseling_freq",
    "Q7P2O18_cat_skill_detail_precision",
    "Q7P2O12_cat_skill_presentation",
    "Q7P2O1_cat_skill_dexterity",
    "Q12P2O14_cat_work_with_enthusiasm",
    "Q7P2O2_cat_skill_creativity",
    "Q16P1_cat_worst_subject_grade_9",
    "Q12P2O12_cat_job_meaningfulness",
    "Q2P2O5_career_guidance_field_trip_freq",
    "Q3P2O2_cat_visit_vocational_training_center_freq",
    "Q12P2O7_cat_career_built_from_own_ability",
    "Q12P1_cat_parent_occ",
    "Q5P2O1_cat_knowledge_skill_understanding_influence",
    "Q7P2O6_cat_skill_writing",
    "Q5P2O19_cat_work_environment_fit_influence",
    "Q7P2O10_cat_skill_speaking",
    "Q2P2O1_cat_career_guidance_basic_science_freq",
    "Q12P2O4_cat_future_specialization_expandable",
    "Q10P2O15_cat_high_income_potential",
    "Q7P2O5_cat_skill_analysis",
    "Q7P2O16_cat_skill_resilience_risk",
    "Q7P2O7_cat_skill_imagination",
    "Q5P2O21_cat_other_factor_influence",
    "Q12P2O10_cat_goal_achievement_satisfaction",
    "Q4P2O10_cat_training_info_and_application_guidance",
    "Q7P2O3_cat_skill_orientation",
    "Q2P2O4_career_guidance_technical_training_freq",
    "Q12P2O15_cat_maximizing_own_capability_at_work",
    "Q5P2O15_cat_occupation_popularity_influence",
    "Q12P2O9_cat_overall_career_satisfaction",
]

