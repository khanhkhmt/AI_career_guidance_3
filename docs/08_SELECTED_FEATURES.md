# 08. Danh Sách 45 Feature Được Chọn

Tài liệu này liệt kê chính xác 45 feature được chọn cho model tốt nhất hiện tại.

## Thông tin model

| Thuộc tính | Giá trị |
| --- | --- |
| Model version | `xgb_extended_best_v2` |
| Artifact | `ai/artifacts/xgb_extended_best_v2/pipeline.joblib` |
| Feature set version | `notebook_top_45_v1` |
| Số feature | `45` |
| Thuật toán | `XGBClassifier` |
| Label policy | `four_class` |
| Test accuracy | `0.7695` |
| Weighted F1 | `0.7474` |
| Macro F1 | `0.5889` |
| CV accuracy mean | `0.7306` |

Nguồn feature gốc: `ai/artifacts/xgb_extended_best_v2/feature_schema.json`.

## Danh sách feature

| STT | Mã feature | Tên diễn giải tiếng Việt | Nhóm ý nghĩa |
| ---: | --- | --- | --- |
| 1 | `Q11P1_cat_most_successful_occ_from_guidance` | Nhóm nghề được xem là thành công nhất từ hoạt động hướng nghiệp | Định hướng nghề nghiệp trước đó |
| 2 | `Q5P1_cat_gender` | Giới tính | Thông tin nền |
| 3 | `Q6P2O1_cat_engineering_technology_interest` | Mức độ quan tâm đến nhóm Kĩ thuật, công nghệ | Sở thích nhóm ngành |
| 4 | `Q3P2O1_cat_visit_continuing_education_center_freq` | Tần suất tham quan trung tâm giáo dục thường xuyên | Trải nghiệm hướng nghiệp |
| 5 | `Q11P2O2_cat_continue_current_job` | Mức độ đồng ý về việc tiếp tục công việc/ngành hiện tại | Cảm nhận về lựa chọn hiện tại |
| 6 | `Q3P2O6_cat_visit_job_introduction_center_freq` | Tần suất tham quan trung tâm giới thiệu việc làm | Trải nghiệm hướng nghiệp |
| 7 | `Q17P1_cat_favorite_subject_grade_9` | Môn học yêu thích nhất ở lớp 9 | Học tập |
| 8 | `Q3P2O3_cat_visit_industrial_enterprise_freq` | Tần suất tham quan doanh nghiệp/cơ sở sản xuất công nghiệp | Trải nghiệm hướng nghiệp |
| 9 | `Q3P2O4_cat_visit_technical_orientation_center_freq` | Tần suất tham quan trung tâm định hướng kĩ thuật | Trải nghiệm hướng nghiệp |
| 10 | `Q18P1_cat_least_favorite_subject_grade_9` | Môn học ít yêu thích nhất ở lớp 9 | Học tập |
| 11 | `Q10P1_cat_job_changed` | Học sinh/người khảo sát đã từng thay đổi nghề/ngành hay chưa | Lịch sử định hướng |
| 12 | `Q3P2O7_cat_visit_traditional_craft_village_freq` | Tần suất tham quan làng nghề truyền thống | Trải nghiệm hướng nghiệp |
| 13 | `Q6P2O4_cat_social_service_interest` | Mức độ quan tâm đến nhóm Xã hội/dịch vụ xã hội | Sở thích nhóm ngành |
| 14 | `Q10P2O2_cat_fit_ability` | Mức độ đồng ý rằng ngành/trường phù hợp với năng lực bản thân | Yếu tố lựa chọn ngành/trường |
| 15 | `Q3P2O5_cat_visit_university_facility_freq` | Tần suất tham quan cơ sở đại học/cao đẳng | Trải nghiệm hướng nghiệp |
| 16 | `Q6P2O5_cat_management_business_interest` | Mức độ quan tâm đến nhóm Quản lý/kinh doanh | Sở thích nhóm ngành |
| 17 | `Q2P2O3_cat_career_guidance_extracurricular_freq` | Tần suất tham gia hoạt động ngoại khóa hướng nghiệp | Hoạt động hướng nghiệp |
| 18 | `Q12P2O11_cat_interest_in_current_job` | Mức độ hứng thú với công việc/ngành hiện tại | Cảm nhận về lựa chọn hiện tại |
| 19 | `Q6P2O6_cat_clerical_office_interest` | Mức độ quan tâm đến nhóm Nghiệp vụ/văn phòng | Sở thích nhóm ngành |
| 20 | `Q3P2O8_cat_visit_other_facility_freq` | Tần suất tham quan cơ sở hướng nghiệp khác | Trải nghiệm hướng nghiệp |
| 21 | `Q15P1_cat_best_subject_grade_9` | Môn học có kết quả tốt nhất ở lớp 9 | Học tập |
| 22 | `Q4P2O8_cat_campus_and_vocational_school_visit` | Có tham gia hoạt động tham quan trường/cơ sở đào tạo nghề | Hoạt động hướng nghiệp |
| 23 | `Q7P2O11_cat_skill_listening` | Kỹ năng lắng nghe | Kỹ năng cá nhân |
| 24 | `Q11P2O3_cat_recommend_field_to_juniors` | Mức độ sẵn sàng giới thiệu ngành/lĩnh vực này cho khóa sau | Cảm nhận về lựa chọn hiện tại |
| 25 | `Q2P2O6_career_guidance_counseling_freq` | Tần suất được tư vấn hướng nghiệp | Hoạt động hướng nghiệp |
| 26 | `Q7P2O18_cat_skill_detail_precision` | Kỹ năng chú ý chi tiết và độ chính xác | Kỹ năng cá nhân |
| 27 | `Q7P2O12_cat_skill_presentation` | Kỹ năng thuyết trình | Kỹ năng cá nhân |
| 28 | `Q7P2O1_cat_skill_dexterity` | Kỹ năng khéo léo/thao tác thực hành | Kỹ năng cá nhân |
| 29 | `Q12P2O14_cat_work_with_enthusiasm` | Mức độ làm việc/học tập với sự nhiệt tình | Cảm nhận và động lực |
| 30 | `Q7P2O2_cat_skill_creativity` | Kỹ năng sáng tạo | Kỹ năng cá nhân |
| 31 | `Q16P1_cat_worst_subject_grade_9` | Môn học có kết quả thấp nhất ở lớp 9 | Học tập |
| 32 | `Q12P2O12_cat_job_meaningfulness` | Mức độ cảm nhận công việc/ngành hiện tại có ý nghĩa | Cảm nhận về lựa chọn hiện tại |
| 33 | `Q2P2O5_career_guidance_field_trip_freq` | Tần suất tham gia chuyến tham quan/thực tế hướng nghiệp | Hoạt động hướng nghiệp |
| 34 | `Q3P2O2_cat_visit_vocational_training_center_freq` | Tần suất tham quan trung tâm đào tạo nghề | Trải nghiệm hướng nghiệp |
| 35 | `Q12P2O7_cat_career_built_from_own_ability` | Mức độ tin rằng nghề nghiệp được xây dựng từ năng lực bản thân | Cảm nhận và tự đánh giá |
| 36 | `Q12P1_cat_parent_occ` | Nghề nghiệp của cha/phụ huynh | Nền tảng gia đình |
| 37 | `Q5P2O1_cat_knowledge_skill_understanding_influence` | Mức độ ảnh hưởng của hiểu biết về kiến thức/kỹ năng nghề | Yếu tố ảnh hưởng lựa chọn nghề |
| 38 | `Q7P2O6_cat_skill_writing` | Kỹ năng viết | Kỹ năng cá nhân |
| 39 | `Q5P2O19_cat_work_environment_fit_influence` | Mức độ ảnh hưởng của sự phù hợp với môi trường làm việc | Yếu tố ảnh hưởng lựa chọn nghề |
| 40 | `Q7P2O10_cat_skill_speaking` | Kỹ năng nói/giao tiếp bằng lời | Kỹ năng cá nhân |
| 41 | `Q2P2O1_cat_career_guidance_basic_science_freq` | Tần suất được hướng nghiệp qua nội dung khoa học cơ bản | Hoạt động hướng nghiệp |
| 42 | `Q12P2O4_cat_future_specialization_expandable` | Mức độ tin rằng chuyên môn tương lai có thể mở rộng | Triển vọng nghề nghiệp |
| 43 | `Q10P2O15_cat_high_income_potential` | Mức độ quan tâm đến tiềm năng thu nhập cao | Yếu tố lựa chọn ngành/trường |
| 44 | `Q7P2O5_cat_skill_analysis` | Kỹ năng phân tích | Kỹ năng cá nhân |
| 45 | `Q7P2O16_cat_skill_resilience_risk` | Kỹ năng chịu áp lực/chấp nhận rủi ro/khả năng bền bỉ | Kỹ năng cá nhân |

## Nhóm hóa nhanh

| Nhóm ý nghĩa | Số feature |
| --- | ---: |
| Trải nghiệm và hoạt động hướng nghiệp | 11 |
| Kỹ năng cá nhân | 9 |
| Cảm nhận, động lực và tự đánh giá | 8 |
| Sở thích nhóm ngành | 4 |
| Học tập | 4 |
| Yếu tố lựa chọn ngành/trường/nghề | 4 |
| Thông tin nền, gia đình và lịch sử định hướng | 5 |

## Ghi chú sử dụng

- Frontend cần dùng đúng 45 mã feature này khi gọi model `xgb_extended_best_v2`.
- Backend nên validate theo `feature_set_version = notebook_top_45_v1`.
- Không đổi tên cột hoặc thứ tự feature trong artifact; pipeline đã lưu sẽ tự xử lý theo danh sách này.
- Một số feature phản ánh cảm nhận về công việc/ngành hiện tại. Nếu hệ thống chuyển sang dùng cho học sinh chưa có trải nghiệm nghề nghiệp, cần rà soát lại để tránh rò rỉ thông tin hoặc câu hỏi không phù hợp.
