# 00. Phân Tích Nguồn Hiện Có

Tài liệu này ghi lại những gì đã đọc được từ dataset, notebook và file mô tả dự án cũ. Đây là cơ sở để thiết kế hệ thống production, không phải bản sao nguyên xi của notebook.

## 1. File đã đọc

| Nguồn | Đường dẫn | Ghi chú |
| --- | --- | --- |
| CSV | `c:\Users\buiva\Downloads\archive\data_nckh_ver2.csv` | Dataset chính, 1.307 dòng, 141 cột. |
| Notebook | `c:\Users\buiva\Downloads\solution-nckh-ver5.ipynb` | Notebook trong workspace không tồn tại; bản dùng để phân tích được tìm thấy trong Downloads. |
| HTML mô tả cũ | `c:\Users\buiva\Documents\ExportBlock-3e88322c-7f4a-40e3-9c27-a4de1a8a26b8-Part-1\Project_AI dự đoán nghề nghiệp 32975eb83a1d802fb2e8e6f394e4fdca.html` | Mô tả yêu cầu pipeline, versioning, API `/predict`, `/recommend`, frontend và quản lý. |
| Nội dung bổ sung | Prompt hiện tại | Mô tả kiến trúc 5 lớp, workflow, database Hybrid Relational-JSON. |

## 2. Dataset

- Số dòng: 1.307.
- Số cột: 141.
- Nhãn dự đoán: `label_current_occ`.
- Cột chủ yếu là biến phân loại có tiền tố `_cat_`.
- Nhóm cột chính:
  - `P1`: thông tin nền, trường, lớp, giới tính, dân tộc, tuổi, kế hoạch sau THCS/THPT, nghề cha mẹ, môn học.
  - `P2`: hoạt động hướng nghiệp, tham quan, yếu tố ảnh hưởng, sở thích, kỹ năng, lý do chọn ngành và mức hài lòng.
  - `Q6P2`: 6 điểm sở thích theo nhóm ngành.
  - `Q7P2`: 18 kỹ năng gắn với nhóm ngành.
  - `Q10P2`: 27 yếu tố ảnh hưởng đến lựa chọn trường/ngành.
  - `Q11P2`, `Q12P2`: cảm nhận về lựa chọn nghề nghiệp và hài lòng nghề nghiệp.

### Phân phối nhãn gốc

| Nhóm ngành nghề gốc | Số mẫu | Tỷ lệ xấp xỉ |
| --- | ---: | ---: |
| Xã hội | 753 | 57,61% |
| Kĩ thuật, công nghệ | 211 | 16,14% |
| Quản lý | 133 | 10,18% |
| Nghiệp vụ | 117 | 8,95% |
| Nghiên cứu | 49 | 3,75% |
| Nghệ thuật | 44 | 3,37% |

Dataset mất cân bằng rõ rệt: lớp Xã hội chiếm hơn một nửa dữ liệu, còn Nghệ thuật và Nghiên cứu có rất ít mẫu. Khi báo cáo kết quả, không nên chỉ dùng accuracy; cần dùng thêm macro F1, weighted F1, confusion matrix và độ tin cậy theo lớp.

### Cột thiếu nhiều

| Cột | Số giá trị thiếu |
| --- | ---: |
| `Q10aP1_cat_job_changed_reason` | 952 |
| `Q1cP2_cat_voc_certificate_grade` | 723 |
| `Q1dP2_cat_current_job_related_to_voc_training` | 654 |
| `Q1eP2_voc_skill_in_life` | 651 |
| `Q1aP2_cat_voc_field_in_secondary_school` | 554 |

Notebook đang drop các cột này trước khi train. Trong production cần lưu quyết định này trong metadata của feature set, không hard-code rời rạc.

## 3. Notebook `solution-nckh-ver5.ipynb`

Notebook có 21 code cell và không có markdown giải thích. Luồng chính:

1. Đọc CSV bằng pandas.
2. Chuẩn hóa Unicode cho nhóm cột `Q5P2O*_influence`.
3. Drop 5 cột thiếu nhiều:
   - `Q10aP1_cat_job_changed_reason`
   - `Q1dP2_cat_current_job_related_to_voc_training`
   - `Q1cP2_cat_voc_certificate_grade`
   - `Q1eP2_voc_skill_in_life`
   - `Q1aP2_cat_voc_field_in_secondary_school`
4. Ordinal encoding thủ công cho:
   - Điểm học tập lớp 9.
   - Tần suất hoạt động hướng nghiệp/tham quan.
   - Mức độ ảnh hưởng.
   - Mức độ đúng/sai.
   - Điểm sở thích 1-5.
   - Loại lớp.
   - Mức độ đồng ý.
   - Nhãn nghề nghiệp.
5. LabelEncode các cột object còn lại.
6. Tạo `X` bằng cách bỏ:
   - `label_current_occ`
   - `Q8aP1_cat_post_education_occ`
   - `Q7P1_age`
7. Bỏ 2 lớp ít mẫu: nhãn cũ 1 và 2, tương ứng Nghệ thuật và Nghiên cứu.
8. Reset nhãn còn lại về 0..3.
9. Chỉ giữ 54 đặc trưng.
10. Train `XGBClassifier` và đánh giá với split stratified 80/20.

### Mapping nhãn trong notebook

Nhãn gốc theo `map9`:

| Old label | Nhóm ngành |
| ---: | --- |
| 0 | Kĩ thuật, công nghệ |
| 1 | Nghệ thuật |
| 2 | Nghiên cứu |
| 3 | Xã hội |
| 4 | Quản lý |
| 5 | Nghiệp vụ |

Notebook bỏ old label 1 và 2. Mapping mới:

| New label | Old label | Nhóm ngành |
| ---: | ---: | --- |
| 0 | 0 | Kĩ thuật, công nghệ |
| 1 | 3 | Xã hội |
| 2 | 4 | Quản lý |
| 3 | 5 | Nghiệp vụ |

### Kết quả baseline trong notebook

- Sau khi bỏ 2 lớp ít mẫu: 1.214 mẫu.
- Train/test:
  - Train: 971 dòng, 54 feature.
  - Test: 243 dòng, 54 feature.
- XGBoost baseline:
  - Accuracy: 0,7695.
  - Weighted F1: 0,7508.
  - Macro F1: khoảng 0,60.
  - 5-fold CV accuracy trung bình: 0,7250, độ lệch 2*std khoảng 0,0311.

Classification report cho test set:

| Label mới | Precision | Recall | F1 | Support |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 0,60 | 0,69 | 0,64 | 42 |
| 1 | 0,84 | 0,93 | 0,88 | 151 |
| 2 | 0,54 | 0,26 | 0,35 | 27 |
| 3 | 0,71 | 0,43 | 0,54 | 23 |

Kết luận: model khá tốt với lớp Xã hội nhưng còn yếu ở các lớp nhỏ. Khi triển khai tư vấn, cần hiển thị confidence và không đưa kết luận quá mạnh nếu xác suất thấp hoặc top-2 gần nhau.

### 54 feature baseline

Notebook đang dùng danh sách này làm feature set:

```text
Q11P1_cat_most_successful_occ_from_guidance
Q5P1_cat_gender
Q6P2O1_cat_engineering_technology_interest
Q3P2O1_cat_visit_continuing_education_center_freq
Q11P2O2_cat_continue_current_job
Q3P2O6_cat_visit_job_introduction_center_freq
Q17P1_cat_favorite_subject_grade_9
Q3P2O3_cat_visit_industrial_enterprise_freq
Q3P2O4_cat_visit_technical_orientation_center_freq
Q18P1_cat_least_favorite_subject_grade_9
Q10P1_cat_job_changed
Q3P2O7_cat_visit_traditional_craft_village_freq
Q6P2O4_cat_social_service_interest
Q10P2O2_cat_fit_ability
Q3P2O5_cat_visit_university_facility_freq
Q6P2O5_cat_management_business_interest
Q2P2O3_cat_career_guidance_extracurricular_freq
Q12P2O11_cat_interest_in_current_job
Q6P2O6_cat_clerical_office_interest
Q3P2O8_cat_visit_other_facility_freq
Q15P1_cat_best_subject_grade_9
Q4P2O8_cat_campus_and_vocational_school_visit
Q7P2O11_cat_skill_listening
Q11P2O3_cat_recommend_field_to_juniors
Q2P2O6_career_guidance_counseling_freq
Q7P2O18_cat_skill_detail_precision
Q7P2O12_cat_skill_presentation
Q7P2O1_cat_skill_dexterity
Q12P2O14_cat_work_with_enthusiasm
Q7P2O2_cat_skill_creativity
Q16P1_cat_worst_subject_grade_9
Q12P2O12_cat_job_meaningfulness
Q2P2O5_career_guidance_field_trip_freq
Q3P2O2_cat_visit_vocational_training_center_freq
Q12P2O7_cat_career_built_from_own_ability
Q12P1_cat_parent_occ
Q5P2O1_cat_knowledge_skill_understanding_influence
Q7P2O6_cat_skill_writing
Q5P2O19_cat_work_environment_fit_influence
Q7P2O10_cat_skill_speaking
Q2P2O1_cat_career_guidance_basic_science_freq
Q12P2O4_cat_future_specialization_expandable
Q10P2O15_cat_high_income_potential
Q7P2O5_cat_skill_analysis
Q7P2O16_cat_skill_resilience_risk
Q7P2O7_cat_skill_imagination
Q5P2O21_cat_other_factor_influence
Q12P2O10_cat_goal_achievement_satisfaction
Q4P2O10_cat_training_info_and_application_guidance
Q7P2O3_cat_skill_orientation
Q2P2O4_career_guidance_technical_training_freq
Q12P2O15_cat_maximizing_own_capability_at_work
Q5P2O15_cat_occupation_popularity_influence
Q12P2O9_cat_overall_career_satisfaction
```

## 4. File mô tả dự án cũ

Các ý chính đã đọc được:

- Input cũ được mô tả là khoảng 25 feature, gồm điểm học tập, sở thích, kỹ năng, tính cách, hoạt động ngoại khóa, định hướng ngành và hoàn cảnh học tập.
- Output mong muốn là nhóm ngành nghề như Kĩ thuật công nghệ, Nghệ thuật, Nghiệp vụ, Xã hội.
- Có ý tưởng dùng LLM sau dự đoán để đưa ra ngành cụ thể, kỹ năng và cách học cần phát triển.
- Nhấn mạnh yêu cầu production:
  - Format đúng tên cột và đúng thứ tự cột khi train/inference.
  - Phải build `Pipeline`.
  - Lưu `pipeline.pkl`.
  - Lưu dataset versioning.
  - Lưu model versioning, feature list, config train, metric.
  - API `/predict` trả top nghề, xác suất và giải thích.
  - API `/recommend` dùng kết quả dự đoán để gợi ý kỹ năng/lộ trình.
  - Frontend cần màn hình khảo sát, top nghề phù hợp, biểu đồ xác suất, giải thích và lộ trình gợi ý.

Điểm cần thống nhất: mô tả cũ nói 25 feature, notebook ver5 dùng 54 feature. Thiết kế đề xuất dùng 54 feature làm baseline tái lập được, đồng thời quản lý `feature_set_version` để sau này thử nghiệm phiên bản 25 feature nếu muốn form ngắn hơn.

## 5. Rủi ro cần xử lý trước production

1. Notebook chưa lưu full pipeline preprocessing + model.
2. `LabelEncoder` cho feature nominal có thể tạo thứ tự giả; production nên dùng `OneHotEncoder(handle_unknown="ignore")` cho nominal và `OrdinalEncoder` chỉ cho thang đo có thứ tự thật.
3. Dataset mất cân bằng; accuracy dễ bị lớp Xã hội chi phối.
4. Hai lớp Nghệ thuật và Nghiên cứu bị bỏ khỏi baseline; sản phẩm cần nói rõ phạm vi hoặc dùng chiến lược khác.
5. Một số feature như `continue_current_job`, `interest_in_current_job`, `job_meaningfulness` có thể là thông tin sau khi đã có nghề. Nếu hệ thống dùng cho học sinh hiện tại, cần kiểm tra tránh rò rỉ thông tin tương lai.
6. Cần version hóa schema, feature order, label mapping và model artifact.
7. Cần giải thích XAI được kiểm soát ngôn ngữ: giải thích là bằng chứng hỗ trợ, không phải kết luận tuyệt đối về năng lực học sinh.

## 6. Quyết định thiết kế baseline

- MVP dùng bài toán 4 lớp như notebook để có baseline nhanh.
- Đồng thời thiết kế database và API đủ linh hoạt để mở lại 6 lớp khi có thêm dữ liệu.
- AI layer phải sinh ra:
  - `predicted_label`
  - `probabilities`
  - `confidence`
  - `top_features_positive`
  - `top_features_negative`
  - `global_feature_importance_version`
  - `model_version`
  - `feature_set_version`
- Backend là bộ điều phối, không nhúng logic preprocessing thủ công vào route API.
- Frontend luôn hiển thị cảnh báo khi confidence thấp hoặc top-2 xác suất gần nhau.
