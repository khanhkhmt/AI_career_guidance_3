# API CONTRACT & FEATURE MAPPING

## 1. API Contract — Frontend ↔ Django

### POST /api/v1/auth/login

**Request:**
```json
{ "email": "string", "password": "string" }
```

**Response (200):**
```json
{
  "access_token": "string",
  "token_type": "bearer",
  "user": {
    "id": "uuid-string",
    "email": "string",
    "full_name": "string",
    "role": "student|counselor|admin"
  }
}
```

**Frontend caller:** `auth.api.ts::login()`  
**Auth:** không cần  
**Error:** `{"error": {"code": "...", "message": "...", "details": {}}}`

---

### GET /api/v1/auth/me

**Response (200):** `User` object (4 fields: id, email, full_name, role)  
**Auth:** `Authorization: Bearer <token>`

---

### GET /api/v1/survey-templates/active

**Response (200):**
```json
{
  "template_id": "career_survey_v1",
  "feature_set_version": "notebook_top_45_v1",
  "model_version": "xgb_extended_best_v2",
  "sections": [
    {
      "title": "Thông tin nền và học tập",
      "description": null,
      "fields": [
        {
          "name": "Q5P1_cat_gender",
          "label": "Giới tính",
          "type": "single_select",
          "required": true,
          "options": ["Nam", "Nữ", "Khác"],
          "description": null
        }
      ]
    }
  ]
}
```

---

### POST /api/v1/predictions

**Request:**
```json
{
  "feature_set_version": "notebook_top_45_v1",
  "features": {
    "Q5P1_cat_gender": "Nam",
    "Q11P1_cat_most_successful_occ_from_guidance": "Kĩ thuật, công nghệ",
    "...": "..."
  }
}
```

**Response (201):**
```json
{
  "prediction_id": "uuid",
  "student_id": "uuid",
  "survey_response_id": "uuid|null",
  "model_version": "xgb_extended_best_v2",
  "feature_set_version": "notebook_top_45_v1",
  "predicted_label": "engineering_technology",
  "predicted_label_vi": "Kĩ thuật, công nghệ",
  "confidence": 0.84,
  "probabilities": [
    {"label": "engineering_technology", "label_vi": "Kĩ thuật, công nghệ", "probability": 0.84},
    {"label": "management", "label_vi": "Quản lý", "probability": 0.09},
    {"label": "social", "label_vi": "Xã hội", "probability": 0.05},
    {"label": "clerical_office", "label_vi": "Nghiệp vụ", "probability": 0.02}
  ],
  "warning_flags": [],
  "explanation": {
    "positive": [
      {"feature": "Q6P2O1_cat_engineering_technology_interest", "display_name": "Mức quan tâm nhóm Kĩ thuật, công nghệ", "value": "Rất cao", "impact": 0.25}
    ],
    "negative": [
      {"feature": "Q3P2O1_cat_visit_continuing_education_center_freq", "display_name": "Tần suất tham quan trung tâm giáo dục thường xuyên", "value": "Chưa bao giờ", "impact": -0.18}
    ]
  },
  "created_at": "2026-05-16T10:00:00+07:00"
}
```

**Warning flags có thể có:** `"low_confidence"`, `"ambiguous_top_classes"`

---

### POST /api/v1/recommendations

**Request:** `{"prediction_id": "uuid"}`  
**Response (200):** `{"prediction_id": "uuid", "recommendation": "string (multiline)"}`

---

### GET /api/v1/students

**Response (200):**
```json
[
  {
    "id": "uuid",
    "student_code": "HN-12A1-2401",
    "full_name": "Nguyễn Minh Anh",
    "school_name": "THPT Chu Văn An",
    "class_name": "12A1",
    "profile_data": {}
  }
]
```

**Auth:** admin hoặc counselor

---

### GET /api/v1/students/{id}/predictions

**Response (200):** array of PredictionResult  
**Auth:** owner (student) hoặc admin/counselor

---

### GET /api/v1/admin/model-versions

**Response (200):**
```json
[
  {
    "id": "uuid",
    "version": "xgb_extended_best_v2",
    "feature_set_version": "notebook_top_45_v1",
    "artifact_uri": "/path/to/artifacts",
    "metrics": {"test_accuracy": 0.7695},
    "config": {},
    "is_active": true
  }
]
```

---

### GET /api/v1/admin/statistics

**Response (200):**
```json
{
  "total_students": 12,
  "total_predictions": 12,
  "average_confidence": 0.6983,
  "low_confidence_count": 2,
  "warning_count": 4,
  "label_distribution": [{"label": "Kĩ thuật, công nghệ", "count": 4}],
  "confidence_buckets": [{"label": "Cao", "count": 5}, {"label": "Trung binh", "count": 5}, {"label": "Thap", "count": 2}],
  "warning_distribution": [{"label": "Can xem lai", "count": 4}, {"label": "On dinh", "count": 8}]
}
```

---

## 2. Feature Mapping (active artifact: xgb_extended_best_v2)

| # | Feature name (AI) | Display name (Vietnamese) | Type | Options |
|---|---|---|---|---|
| 1 | Q11P1_cat_most_successful_occ_from_guidance | Nhóm nghề thành công nhất từ hoạt động hướng nghiệp | single_select | CAREER_OPTIONS |
| 2 | Q5P1_cat_gender | Giới tính | single_select | [Nam, Nữ, Khác] |
| 3 | Q6P2O1_cat_engineering_technology_interest | Mức quan tâm nhóm Kĩ thuật, công nghệ | scale_1_5 | AGREEMENT_OPTIONS |
| 4 | Q3P2O1_cat_visit_continuing_education_center_freq | Tần suất tham quan trung tâm giáo dục thường xuyên | single_select | FREQUENCY_OPTIONS |
| 5 | Q11P2O2_cat_continue_current_job | Mức đồng ý tiếp tục ngành/công việc hiện tại | scale_1_5 | AGREEMENT_OPTIONS |
| 6 | Q3P2O6_cat_visit_job_introduction_center_freq | Tần suất tham quan trung tâm giới thiệu việc làm | single_select | FREQUENCY_OPTIONS |
| 7 | Q17P1_cat_favorite_subject_grade_9 | Môn học yêu thích nhất lớp 9 | single_select | SUBJECT_OPTIONS |
| 8 | Q3P2O3_cat_visit_industrial_enterprise_freq | Tần suất tham quan doanh nghiệp/cơ sở công nghiệp | single_select | FREQUENCY_OPTIONS |
| 9 | Q3P2O4_cat_visit_technical_orientation_center_freq | Tần suất tham quan trung tâm định hướng kĩ thuật | single_select | FREQUENCY_OPTIONS |
| 10 | Q18P1_cat_least_favorite_subject_grade_9 | Môn học ít yêu thích nhất lớp 9 | single_select | SUBJECT_OPTIONS |
| 11 | Q10P1_cat_job_changed | Đã từng thay đổi nghề/ngành hay chưa | single_select | [Chưa, Có] |
| 12 | Q3P2O7_cat_visit_traditional_craft_village_freq | Tần suất tham quan làng nghề truyền thống | single_select | FREQUENCY_OPTIONS |
| 13 | Q6P2O4_cat_social_service_interest | Mức quan tâm nhóm Xã hội | scale_1_5 | AGREEMENT_OPTIONS |
| 14 | Q10P2O2_cat_fit_ability | Ngành/trường phù hợp với năng lực bản thân | scale_1_5 | AGREEMENT_OPTIONS |
| 15 | Q3P2O5_cat_visit_university_facility_freq | Tần suất tham quan cơ sở đại học/cao đẳng | single_select | FREQUENCY_OPTIONS |
| 16 | Q6P2O5_cat_management_business_interest | Mức quan tâm nhóm Quản lý/kinh doanh | scale_1_5 | AGREEMENT_OPTIONS |
| 17 | Q2P2O3_cat_career_guidance_extracurricular_freq | Tần suất tham gia ngoại khóa hướng nghiệp | single_select | FREQUENCY_OPTIONS |
| 18 | Q12P2O11_cat_interest_in_current_job | Mức hứng thú với ngành/công việc hiện tại | scale_1_5 | AGREEMENT_OPTIONS |
| 19 | Q6P2O6_cat_clerical_office_interest | Mức quan tâm nhóm Nghiệp vụ/văn phòng | scale_1_5 | AGREEMENT_OPTIONS |
| 20 | Q3P2O8_cat_visit_other_facility_freq | Tần suất tham quan cơ sở hướng nghiệp khác | single_select | FREQUENCY_OPTIONS |
| 21 | Q15P1_cat_best_subject_grade_9 | Môn học có kết quả tốt nhất lớp 9 | single_select | SUBJECT_OPTIONS |
| 22 | Q4P2O8_cat_campus_and_vocational_school_visit | Có tham gia tham quan trường/cơ sở đào tạo nghề | single_select | [Chưa, Có] |
| 23 | Q7P2O11_cat_skill_listening | Kĩ năng lắng nghe | scale_1_5 | AGREEMENT_OPTIONS |
| 24 | Q11P2O3_cat_recommend_field_to_juniors | Sẵn sàng giới thiệu ngành/lĩnh vực cho khóa sau | scale_1_5 | AGREEMENT_OPTIONS |
| 25 | Q2P2O6_career_guidance_counseling_freq | Tần suất được tư vấn hướng nghiệp | single_select | FREQUENCY_OPTIONS |
| 26 | Q7P2O18_cat_skill_detail_precision | Kĩ năng chú ý chi tiết và chính xác | scale_1_5 | AGREEMENT_OPTIONS |
| 27 | Q7P2O12_cat_skill_presentation | Kĩ năng thuyết trình | scale_1_5 | AGREEMENT_OPTIONS |
| 28 | Q7P2O1_cat_skill_dexterity | Kĩ năng khéo léo/thực hành | scale_1_5 | AGREEMENT_OPTIONS |
| 29 | Q12P2O14_cat_work_with_enthusiasm | Mức độ làm việc/học tập nhiệt tình | scale_1_5 | AGREEMENT_OPTIONS |
| 30 | Q7P2O2_cat_skill_creativity | Kĩ năng sáng tạo | scale_1_5 | AGREEMENT_OPTIONS |
| 31 | Q16P1_cat_worst_subject_grade_9 | Môn học có kết quả thấp nhất lớp 9 | single_select | SUBJECT_OPTIONS |
| 32 | Q12P2O12_cat_job_meaningfulness | Cảm nhận ngành/công việc hiện tại có ý nghĩa | scale_1_5 | AGREEMENT_OPTIONS |
| 33 | Q2P2O5_career_guidance_field_trip_freq | Tần suất tham gia tham quan/thực tế hướng nghiệp | single_select | FREQUENCY_OPTIONS |
| 34 | Q3P2O2_cat_visit_vocational_training_center_freq | Tần suất tham quan trung tâm đào tạo nghề | single_select | FREQUENCY_OPTIONS |
| 35 | Q12P2O7_cat_career_built_from_own_ability | Nghề nghiệp được xây dựng từ năng lực bản thân | scale_1_5 | AGREEMENT_OPTIONS |
| 36 | Q12P1_cat_parent_occ | Nghề nghiệp của cha/phụ huynh | single_select | CAREER_OPTIONS |
| 37 | Q5P2O1_cat_knowledge_skill_understanding_influence | Ảnh hưởng của hiểu biết kiến thức/kĩ năng nghề | scale_1_5 | AGREEMENT_OPTIONS |
| 38 | Q7P2O6_cat_skill_writing | Kĩ năng viết | scale_1_5 | AGREEMENT_OPTIONS |
| 39 | Q5P2O19_cat_work_environment_fit_influence | Ảnh hưởng của môi trường làm việc phù hợp | scale_1_5 | AGREEMENT_OPTIONS |
| 40 | Q7P2O10_cat_skill_speaking | Kĩ năng nói/giao tiếp | scale_1_5 | AGREEMENT_OPTIONS |
| 41 | Q2P2O1_cat_career_guidance_basic_science_freq | Tần suất hướng nghiệp qua khoa học cơ bản | single_select | FREQUENCY_OPTIONS |
| 42 | Q12P2O4_cat_future_specialization_expandable | Chuyên môn tương lai có thể mở rộng | scale_1_5 | AGREEMENT_OPTIONS |
| 43 | Q10P2O15_cat_high_income_potential | Quan tâm tiềm năng thu nhập cao | scale_1_5 | AGREEMENT_OPTIONS |
| 44 | Q7P2O5_cat_skill_analysis | Kĩ năng phân tích | scale_1_5 | AGREEMENT_OPTIONS |
| 45 | Q7P2O16_cat_skill_resilience_risk | Kĩ năng chịu áp lực/chấp nhận rủi ro | scale_1_5 | AGREEMENT_OPTIONS |

**Option values:**
- `AGREEMENT_OPTIONS` = ["Rất thấp", "Thấp", "Trung bình", "Cao", "Rất cao"]
- `FREQUENCY_OPTIONS` = ["Chưa bao giờ", "Hiếm khi", "Thỉnh thoảng", "Thường xuyên", "Rất thường xuyên"]
- `SUBJECT_OPTIONS` = ["Toán", "Ngữ văn", "Vật lý", "Hóa học", "Sinh học", "Lịch sử", "Địa lý", "Ngoại ngữ", "Tin học"]
- `CAREER_OPTIONS` = ["Kĩ thuật, công nghệ", "Xã hội", "Quản lý", "Nghiệp vụ", "Nghệ thuật", "Nghiên cứu"]

**Confidence policy:**
- `low_confidence_threshold` = 0.55 → thêm `"low_confidence"` vào warning_flags
- `ambiguous_margin_threshold` = 0.10 → thêm `"ambiguous_top_classes"` vào warning_flags

**Labels (4-class):**

| Code | Vietnamese |
|---|---|
| engineering_technology | Kĩ thuật, công nghệ |
| social | Xã hội |
| management | Quản lý |
| clerical_office | Nghiệp vụ |

## 3. Internal API Contract — Django ↔ Model Service

### POST /internal/predict

**Request:** `{"features": {"<feature_name>": "<value>", ...}}`  
**Response (200):** Full PredictResponse với model_version, predicted_label, confidence, probabilities, warning_flags, explanation, latency_ms

### GET /internal/health

**Response (200):** `{"status": "ok"}`

### GET /internal/model-info

**Response (200):** ModelInfoResponse với model_version, feature_set_version, feature_count, labels, confidence_policy
