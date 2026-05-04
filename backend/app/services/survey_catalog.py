from __future__ import annotations

from pathlib import Path

from ai.career_ai.inference import load_artifact
from backend.app.core.config import get_settings
from backend.app.schemas.survey import SurveyField, SurveySection, SurveyTemplateRead


FEATURE_LABELS: dict[str, str] = {
    "Q11P1_cat_most_successful_occ_from_guidance": "Nhóm nghề thành công nhất từ hoạt động hướng nghiệp",
    "Q5P1_cat_gender": "Giới tính",
    "Q6P2O1_cat_engineering_technology_interest": "Mức quan tâm nhóm Kĩ thuật, công nghệ",
    "Q3P2O1_cat_visit_continuing_education_center_freq": "Tần suất tham quan trung tâm giáo dục thường xuyên",
    "Q11P2O2_cat_continue_current_job": "Mức đồng ý tiếp tục ngành/công việc hiện tại",
    "Q3P2O6_cat_visit_job_introduction_center_freq": "Tần suất tham quan trung tâm giới thiệu việc làm",
    "Q17P1_cat_favorite_subject_grade_9": "Môn học yêu thích nhất lớp 9",
    "Q3P2O3_cat_visit_industrial_enterprise_freq": "Tần suất tham quan doanh nghiệp/cơ sở công nghiệp",
    "Q3P2O4_cat_visit_technical_orientation_center_freq": "Tần suất tham quan trung tâm định hướng kĩ thuật",
    "Q18P1_cat_least_favorite_subject_grade_9": "Môn học ít yêu thích nhất lớp 9",
    "Q10P1_cat_job_changed": "Đã từng thay đổi nghề/ngành hay chưa",
    "Q3P2O7_cat_visit_traditional_craft_village_freq": "Tần suất tham quan làng nghề truyền thống",
    "Q6P2O4_cat_social_service_interest": "Mức quan tâm nhóm Xã hội",
    "Q10P2O2_cat_fit_ability": "Ngành/trường phù hợp với năng lực bản thân",
    "Q3P2O5_cat_visit_university_facility_freq": "Tần suất tham quan cơ sở đại học/cao đẳng",
    "Q6P2O5_cat_management_business_interest": "Mức quan tâm nhóm Quản lý/kinh doanh",
    "Q2P2O3_cat_career_guidance_extracurricular_freq": "Tần suất tham gia ngoại khóa hướng nghiệp",
    "Q12P2O11_cat_interest_in_current_job": "Mức hứng thú với ngành/công việc hiện tại",
    "Q6P2O6_cat_clerical_office_interest": "Mức quan tâm nhóm Nghiệp vụ/văn phòng",
    "Q3P2O8_cat_visit_other_facility_freq": "Tần suất tham quan cơ sở hướng nghiệp khác",
    "Q15P1_cat_best_subject_grade_9": "Môn học có kết quả tốt nhất lớp 9",
    "Q4P2O8_cat_campus_and_vocational_school_visit": "Có tham gia tham quan trường/cơ sở đào tạo nghề",
    "Q7P2O11_cat_skill_listening": "Kĩ năng lắng nghe",
    "Q11P2O3_cat_recommend_field_to_juniors": "Sẵn sàng giới thiệu ngành/lĩnh vực cho khóa sau",
    "Q2P2O6_career_guidance_counseling_freq": "Tần suất được tư vấn hướng nghiệp",
    "Q7P2O18_cat_skill_detail_precision": "Kĩ năng chú ý chi tiết và chính xác",
    "Q7P2O12_cat_skill_presentation": "Kĩ năng thuyết trình",
    "Q7P2O1_cat_skill_dexterity": "Kĩ năng khéo léo/thực hành",
    "Q12P2O14_cat_work_with_enthusiasm": "Mức độ làm việc/học tập nhiệt tình",
    "Q7P2O2_cat_skill_creativity": "Kĩ năng sáng tạo",
    "Q16P1_cat_worst_subject_grade_9": "Môn học có kết quả thấp nhất lớp 9",
    "Q12P2O12_cat_job_meaningfulness": "Cảm nhận ngành/công việc hiện tại có ý nghĩa",
    "Q2P2O5_career_guidance_field_trip_freq": "Tần suất tham gia tham quan/thực tế hướng nghiệp",
    "Q3P2O2_cat_visit_vocational_training_center_freq": "Tần suất tham quan trung tâm đào tạo nghề",
    "Q12P2O7_cat_career_built_from_own_ability": "Nghề nghiệp được xây dựng từ năng lực bản thân",
    "Q12P1_cat_parent_occ": "Nghề nghiệp của cha/phụ huynh",
    "Q5P2O1_cat_knowledge_skill_understanding_influence": "Ảnh hưởng của hiểu biết kiến thức/kĩ năng nghề",
    "Q7P2O6_cat_skill_writing": "Kĩ năng viết",
    "Q5P2O19_cat_work_environment_fit_influence": "Ảnh hưởng của môi trường làm việc phù hợp",
    "Q7P2O10_cat_skill_speaking": "Kĩ năng nói/giao tiếp",
    "Q2P2O1_cat_career_guidance_basic_science_freq": "Tần suất hướng nghiệp qua khoa học cơ bản",
    "Q12P2O4_cat_future_specialization_expandable": "Chuyên môn tương lai có thể mở rộng",
    "Q10P2O15_cat_high_income_potential": "Quan tâm tiềm năng thu nhập cao",
    "Q7P2O5_cat_skill_analysis": "Kĩ năng phân tích",
    "Q7P2O16_cat_skill_resilience_risk": "Kĩ năng chịu áp lực/chấp nhận rủi ro",
}

CAREER_OPTIONS = ["Kĩ thuật, công nghệ", "Xã hội", "Quản lý", "Nghiệp vụ", "Nghệ thuật", "Nghiên cứu"]
SUBJECT_OPTIONS = ["Toán", "Ngữ văn", "Vật lý", "Hóa học", "Sinh học", "Lịch sử", "Địa lý", "Ngoại ngữ", "Tin học"]
YES_NO_OPTIONS = ["Chưa", "Có"]
FREQUENCY_OPTIONS = ["Chưa bao giờ", "Hiếm khi", "Thỉnh thoảng", "Thường xuyên", "Rất thường xuyên"]
AGREEMENT_OPTIONS = ["Rất thấp", "Thấp", "Trung bình", "Cao", "Rất cao"]


def display_name(feature: str) -> str:
    return FEATURE_LABELS.get(feature, feature)


class SurveyCatalogService:
    def __init__(self, artifact_dir: Path | None = None):
        self.artifact_dir = artifact_dir or get_settings().active_artifact_dir
        self._bundle: dict | None = None

    @property
    def bundle(self) -> dict:
        if self._bundle is None:
            self._bundle = load_artifact(self.artifact_dir)
        return self._bundle

    def active_template(self) -> SurveyTemplateRead:
        feature_schema = self.bundle["feature_schema"]
        features = feature_schema["features"]
        return SurveyTemplateRead(
            template_id="career_survey_v1",
            feature_set_version=feature_schema["feature_set_version"],
            model_version=self.bundle["manifest"]["model_version"],
            sections=[
                SurveySection(
                    title="Thông tin nền và học tập",
                    fields=[self._field(feature) for feature in features if self._group(feature) == "profile"],
                ),
                SurveySection(
                    title="Trải nghiệm hướng nghiệp",
                    fields=[self._field(feature) for feature in features if self._group(feature) == "orientation"],
                ),
                SurveySection(
                    title="Sở thích, kĩ năng và yếu tố lựa chọn",
                    fields=[self._field(feature) for feature in features if self._group(feature) == "skills"],
                ),
                SurveySection(
                    title="Cảm nhận và động lực",
                    fields=[self._field(feature) for feature in features if self._group(feature) == "motivation"],
                ),
            ],
        )

    def feature_names(self) -> list[str]:
        return list(self.bundle["feature_schema"]["features"])

    def normalize_answers(self, answers: dict[str, object]) -> dict[str, object]:
        required = self.feature_names()
        missing = [feature for feature in required if answers.get(feature) in (None, "")]
        if missing:
            from backend.app.core.errors import AppError

            raise AppError(
                "FEATURE_SCHEMA_MISMATCH",
                "Input thiếu feature bắt buộc.",
                422,
                {"missing_features": missing},
            )
        return {feature: answers.get(feature) for feature in required}

    def _field(self, feature: str) -> SurveyField:
        if feature == "Q5P1_cat_gender":
            return SurveyField(name=feature, label=display_name(feature), type="single_select", options=["Nam", "Nữ", "Khác"])
        if "subject" in feature:
            return SurveyField(name=feature, label=display_name(feature), type="single_select", options=SUBJECT_OPTIONS)
        if feature in {"Q11P1_cat_most_successful_occ_from_guidance", "Q12P1_cat_parent_occ"}:
            return SurveyField(name=feature, label=display_name(feature), type="single_select", options=CAREER_OPTIONS)
        if "job_changed" in feature or "visit" in feature and "campus" in feature:
            return SurveyField(name=feature, label=display_name(feature), type="single_select", options=YES_NO_OPTIONS)
        if "freq" in feature:
            return SurveyField(name=feature, label=display_name(feature), type="single_select", options=FREQUENCY_OPTIONS)
        return SurveyField(name=feature, label=display_name(feature), type="scale_1_5", options=AGREEMENT_OPTIONS)

    def _group(self, feature: str) -> str:
        if any(token in feature for token in ("gender", "subject", "parent_occ", "most_successful")):
            return "profile"
        if any(token in feature for token in ("visit", "guidance", "campus")):
            return "orientation"
        if any(token in feature for token in ("skill", "interest", "influence", "fit", "income")):
            return "skills"
        return "motivation"
