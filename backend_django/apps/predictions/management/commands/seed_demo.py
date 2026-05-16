"""
Management command: python manage.py seed_demo

Seeds demo users, one student profile, one ModelVersion from the active artifact,
and 12 realistic students with predictions for dashboard/counselor testing.
Safe to re-run (idempotent via guard checks).
"""
from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand

from apps.accounts.models import User
from apps.predictions.models import ModelVersion, PredictionResult, XAIExplanation
from apps.students.models import Student
from apps.surveys.models import SurveyResponse


def _load_json(path: Path) -> dict:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


class Command(BaseCommand):
    help = "Seed demo users, students, and prediction data"

    def handle(self, *args, **options) -> None:
        self.stdout.write("Seeding demo data...")
        artifact_dir = Path(settings.ACTIVE_ARTIFACT_DIR)

        # --- Demo users ---
        demo_users = [
            ("student@example.com", "student123", "Học sinh mẫu", "student"),
            ("counselor@example.com", "counselor123", "Cố vấn mẫu", "counselor"),
            ("admin@example.com", "admin123", "Quản trị viên mẫu", "admin"),
        ]
        for email, password, full_name, role in demo_users:
            if not User.objects.filter(email=email).exists():
                User.objects.create_user(email=email, password=password, full_name=full_name, role=role)
                self.stdout.write(f"  Created user: {email}")
            else:
                self.stdout.write(f"  User already exists: {email}")

        student_user = User.objects.get(email="student@example.com")
        if not Student.objects.filter(user=student_user).exists():
            Student.objects.create(
                user=student_user,
                student_code="DEMO-STUDENT",
                full_name="Học sinh mẫu",
                school_name="THPT Mẫu",
                class_name="12A1",
                profile_data={"source": "seed"},
            )
            self.stdout.write("  Created demo student profile")

        # --- ModelVersion from active artifact ---
        manifest = _load_json(artifact_dir / "manifest.json")
        metrics = _load_json(artifact_dir / "metrics.json")
        feature_schema = _load_json(artifact_dir / "feature_schema.json")
        model_version_str = manifest.get("model_version", artifact_dir.name)

        active_model, created = ModelVersion.objects.get_or_create(
            version=model_version_str,
            defaults={
                "feature_set_version": feature_schema.get("feature_set_version", "unknown"),
                "data_version": manifest.get("dataset_path", "data_nckh_ver2"),
                "artifact_uri": str(artifact_dir),
                "label_mapping": {"labels": feature_schema.get("labels", [])},
                "metrics": metrics or manifest.get("metrics", {}),
                "config": manifest,
                "is_active": True,
            },
        )
        if created:
            self.stdout.write(f"  Created ModelVersion: {model_version_str}")
        else:
            self.stdout.write(f"  ModelVersion already exists: {model_version_str}")

        # --- Operational demo data ---
        self._seed_operational(active_model)
        self.stdout.write(self.style.SUCCESS("Demo seed complete."))

    def _seed_operational(self, model: ModelVersion) -> None:
        if Student.objects.filter(student_code="HN-12A1-2401").exists():
            self.stdout.write("  Demo operational data already seeded, skipping.")
            return

        demo_students = [
            {"student_code": "HN-12A1-2401", "full_name": "Nguyễn Minh Anh", "school_name": "THPT Chu Văn An", "class_name": "12A1", "profile_data": {"grade": 12, "city": "Hà Nội", "gpa": 8.6, "interests": ["lập trình", "toán ứng dụng"], "counseling_priority": "portfolio công nghệ"}, "label": ("engineering_technology", "Kĩ thuật, công nghệ"), "confidence": 0.84, "warnings": []},
            {"student_code": "HN-12D2-2402", "full_name": "Trần Gia Huy", "school_name": "THPT Kim Liên", "class_name": "12D2", "profile_data": {"grade": 12, "city": "Hà Nội", "gpa": 7.8, "interests": ["kinh doanh", "sự kiện"], "counseling_priority": "so sánh quản trị và marketing"}, "label": ("management", "Quản lý"), "confidence": 0.71, "warnings": []},
            {"student_code": "HCM-11B3-2403", "full_name": "Lê Phương Thảo", "school_name": "THPT Nguyễn Thị Minh Khai", "class_name": "11B3", "profile_data": {"grade": 11, "city": "TP. Hồ Chí Minh", "gpa": 8.2, "interests": ["truyền thông", "tâm lý học"], "counseling_priority": "xác thực nguyện vọng xã hội"}, "label": ("social", "Xã hội"), "confidence": 0.66, "warnings": []},
            {"student_code": "DN-12C1-2404", "full_name": "Phạm Quốc Bảo", "school_name": "THPT Phan Châu Trinh", "class_name": "12C1", "profile_data": {"grade": 12, "city": "Đà Nẵng", "gpa": 7.1, "interests": ["kế toán", "hành chính"], "counseling_priority": "cần kiểm tra động lực học tập"}, "label": ("clerical_office", "Nghiệp vụ"), "confidence": 0.52, "warnings": ["low_confidence"]},
            {"student_code": "CT-12A2-2405", "full_name": "Võ Khánh Linh", "school_name": "THPT Châu Văn Liêm", "class_name": "12A2", "profile_data": {"grade": 12, "city": "Cần Thơ", "gpa": 8.9, "interests": ["robotics", "vật lý"], "counseling_priority": "tìm ngành kỹ thuật phù hợp"}, "label": ("engineering_technology", "Kĩ thuật, công nghệ"), "confidence": 0.91, "warnings": []},
            {"student_code": "HP-11A4-2406", "full_name": "Đỗ Nhật Nam", "school_name": "THPT Trần Phú", "class_name": "11A4", "profile_data": {"grade": 11, "city": "Hải Phòng", "gpa": 7.4, "interests": ["bán hàng", "phân tích số liệu"], "counseling_priority": "chọn tổ hợp môn lớp 12"}, "label": ("management", "Quản lý"), "confidence": 0.58, "warnings": ["ambiguous_top_classes"]},
            {"student_code": "BD-12B1-2407", "full_name": "Hoàng Mai Chi", "school_name": "THPT Võ Minh Đức", "class_name": "12B1", "profile_data": {"grade": 12, "city": "Bình Dương", "gpa": 8.0, "interests": ["giáo dục", "công tác xã hội"], "counseling_priority": "định hướng ngành xã hội"}, "label": ("social", "Xã hội"), "confidence": 0.79, "warnings": []},
            {"student_code": "QNG-12C2-2408", "full_name": "Bùi Tuấn Kiệt", "school_name": "THPT Lê Khiết", "class_name": "12C2", "profile_data": {"grade": 12, "city": "Quảng Ngãi", "gpa": 6.9, "interests": ["văn phòng", "sổ sách"], "counseling_priority": "cần kế hoạch cải thiện điểm"}, "label": ("clerical_office", "Nghiệp vụ"), "confidence": 0.49, "warnings": ["low_confidence", "ambiguous_top_classes"]},
            {"student_code": "HUE-11D1-2409", "full_name": "Ngô Hải Yến", "school_name": "THPT Hai Bà Trưng", "class_name": "11D1", "profile_data": {"grade": 11, "city": "Huế", "gpa": 8.4, "interests": ["thiết kế nội dung", "ngoại ngữ"], "counseling_priority": "khám phá truyền thông và giáo dục"}, "label": ("social", "Xã hội"), "confidence": 0.62, "warnings": []},
            {"student_code": "HN-12A3-2410", "full_name": "Phan Đức Long", "school_name": "THPT Việt Đức", "class_name": "12A3", "profile_data": {"grade": 12, "city": "Hà Nội", "gpa": 8.1, "interests": ["data", "kinh tế"], "counseling_priority": "phân vân data và tài chính"}, "label": ("engineering_technology", "Kĩ thuật, công nghệ"), "confidence": 0.57, "warnings": ["ambiguous_top_classes"]},
            {"student_code": "HCM-12D4-2411", "full_name": "Đặng Bảo Ngọc", "school_name": "THPT Gia Định", "class_name": "12D4", "profile_data": {"grade": 12, "city": "TP. Hồ Chí Minh", "gpa": 8.7, "interests": ["marketing", "thương mại điện tử"], "counseling_priority": "lộ trình quản trị - marketing"}, "label": ("management", "Quản lý"), "confidence": 0.82, "warnings": []},
            {"student_code": "NA-11C3-2412", "full_name": "Lương Quốc Khánh", "school_name": "THPT Huỳnh Thúc Kháng", "class_name": "11C3", "profile_data": {"grade": 11, "city": "Nghệ An", "gpa": 7.2, "interests": ["hồ sơ", "quy trình"], "counseling_priority": "cần trải nghiệm nghề thực tế"}, "label": ("clerical_office", "Nghiệp vụ"), "confidence": 0.68, "warnings": []},
        ]

        feature_impacts = {
            "engineering_technology": [("math_score", "Điểm Toán", 8.6, 0.31), ("tech_interest", "Hứng thú công nghệ", 5, 0.27), ("logic_activity", "Hoạt động tư duy logic", "CLB Robotics", 0.19)],
            "management": [("leadership", "Trải nghiệm lãnh đạo", "Ban cán sự/CLB", 0.24), ("business_interest", "Hứng thú kinh doanh", 5, 0.22), ("communication", "Giao tiếp - thuyết trình", 4, 0.18)],
            "social": [("social_interest", "Hứng thú hoạt động xã hội", 5, 0.28), ("language_score", "Điểm Ngữ văn/Ngoại ngữ", 8.2, 0.2), ("empathy", "Đồng cảm và lắng nghe", 4, 0.16)],
            "clerical_office": [("detail_orientation", "Tỉ mỉ với số liệu", 4, 0.23), ("office_interest", "Hứng thú nghiệp vụ văn phòng", 4, 0.2), ("stability_preference", "Ưu tiên môi trường ổn định", 5, 0.18)],
        }
        negative_pool = [("career_uncertainty", "Mức độ chắc chắn về nguyện vọng", "chưa rõ", -0.14), ("experience_gap", "Trải nghiệm nghề thực tế", "ít", -0.12), ("subject_gap", "Môn nền cần củng cố", "cần theo dõi", -0.1)]

        base_time = datetime.now(timezone.utc) - timedelta(days=10)
        labels_order = [("engineering_technology", "Kĩ thuật, công nghệ"), ("management", "Quản lý"), ("social", "Xã hội"), ("clerical_office", "Nghiệp vụ")]

        for idx, row in enumerate(demo_students):
            label_code, label_vi = row["label"]
            confidence = float(row["confidence"])

            student = Student.objects.create(
                student_code=row["student_code"],
                full_name=row["full_name"],
                school_name=row["school_name"],
                class_name=row["class_name"],
                profile_data={**row["profile_data"], "source": "realistic_demo_seed"},
            )

            answers = {"grade": row["profile_data"].get("grade", 12), "gpa": row["profile_data"].get("gpa", 7.5)}
            survey = SurveyResponse.objects.create(
                student=student,
                template_id="career_survey_v1",
                answers=answers,
                normalized_features=answers,
            )

            remainder = max(1 - confidence, 0)
            other_vals = [round(remainder * 0.42, 3), round(remainder * 0.33, 3), round(remainder * 0.25, 3)]
            probs: list[dict] = []
            other_idx = 0
            for code, lvi in labels_order:
                prob = confidence if code == label_code else other_vals[other_idx]
                if code != label_code:
                    other_idx += 1
                probs.append({"label": code, "label_vi": lvi, "probability": round(float(prob), 3)})
            probs.sort(key=lambda x: x["probability"], reverse=True)

            prediction = PredictionResult.objects.create(
                student=student,
                survey_response=survey,
                model_version=model,
                predicted_label=label_code,
                predicted_label_vi=label_vi,
                confidence=confidence,
                probabilities=probs,
                warning_flags=row["warnings"],
                input_snapshot=answers,
            )

            positive = [{"feature": f, "display_name": d, "value": v, "impact": i} for f, d, v, i in feature_impacts[label_code]]
            negative = [{"feature": f, "display_name": d, "value": v, "impact": i} for f, d, v, i in negative_pool[: 2 + (idx % 2)]]
            XAIExplanation.objects.create(
                prediction_result=prediction,
                method="demo_feature_importance_proxy",
                local_explanation={"positive": positive, "negative": negative},
                raw_values={"demo": True, "rank": idx + 1},
            )
            self.stdout.write(f"  Seeded student: {row['full_name']}")
