from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.core.config import get_settings
from backend.app.core.security import hash_password
from backend.app.db.session import engine
from backend.app.models import Base, ModelVersion, PredictionResult, Student, SurveyResponse, User, XAIExplanation


def _load_json(path: Path) -> dict:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def init_db() -> None:
    settings = get_settings()
    settings.active_artifact_dir.parent.mkdir(parents=True, exist_ok=True)
    Path("data").mkdir(exist_ok=True)
    Base.metadata.create_all(bind=engine)


def seed_db(db: Session) -> None:
    settings = get_settings()
    demo_users = [
        ("student@example.com", "student123", "Học sinh mẫu", "student"),
        ("counselor@example.com", "counselor123", "Cố vấn mẫu", "counselor"),
        ("admin@example.com", "admin123", "Quản trị viên mẫu", "admin"),
    ]
    for email, password, full_name, role in demo_users:
        existing = db.scalar(select(User).where(User.email == email))
        if existing is None:
            db.add(
                User(
                    email=email,
                    password_hash=hash_password(password),
                    full_name=full_name,
                    role=role,
                )
            )

    db.flush()
    student_user = db.scalar(select(User).where(User.email == "student@example.com"))
    if student_user and db.scalar(select(Student).where(Student.user_id == student_user.id)) is None:
        db.add(
            Student(
                user_id=student_user.id,
                student_code="DEMO-STUDENT",
                full_name="Học sinh mẫu",
                school_name="THPT Mẫu",
                class_name="12A1",
                profile_data={"source": "seed"},
            )
        )

    manifest = _load_json(settings.active_artifact_dir / "manifest.json")
    metrics = _load_json(settings.active_artifact_dir / "metrics.json")
    feature_schema = _load_json(settings.active_artifact_dir / "feature_schema.json")
    model_version = manifest.get("model_version", settings.active_artifact_dir.name)
    active_model = db.scalar(select(ModelVersion).where(ModelVersion.version == model_version))
    if active_model is None:
        active_model = ModelVersion(
            version=model_version,
            feature_set_version=feature_schema.get("feature_set_version", "unknown"),
            data_version=manifest.get("dataset_path", "data_nckh_ver2"),
            artifact_uri=str(settings.active_artifact_dir),
            label_mapping={"labels": feature_schema.get("labels", [])},
            metrics=metrics or manifest.get("metrics", {}),
            config=manifest,
            is_active=True,
        )
        db.add(active_model)

    db.flush()
    _seed_demo_operational_data(db, active_model)

    db.commit()


def _seed_demo_operational_data(db: Session, model: ModelVersion) -> None:
    """Populate realistic demo data for admin and counselor dashboards."""

    if db.scalar(select(Student).where(Student.student_code == "HN-12A1-2401")) is not None:
        return

    demo_students = [
        {
            "student_code": "HN-12A1-2401",
            "full_name": "Nguyễn Minh Anh",
            "school_name": "THPT Chu Văn An",
            "class_name": "12A1",
            "profile_data": {"grade": 12, "city": "Hà Nội", "gpa": 8.6, "interests": ["lập trình", "toán ứng dụng"], "counseling_priority": "portfolio công nghệ"},
            "label": ("engineering_technology", "Kĩ thuật, công nghệ"),
            "confidence": 0.84,
            "warnings": [],
        },
        {
            "student_code": "HN-12D2-2402",
            "full_name": "Trần Gia Huy",
            "school_name": "THPT Kim Liên",
            "class_name": "12D2",
            "profile_data": {"grade": 12, "city": "Hà Nội", "gpa": 7.8, "interests": ["kinh doanh", "sự kiện"], "counseling_priority": "so sánh quản trị và marketing"},
            "label": ("management", "Quản lý"),
            "confidence": 0.71,
            "warnings": [],
        },
        {
            "student_code": "HCM-11B3-2403",
            "full_name": "Lê Phương Thảo",
            "school_name": "THPT Nguyễn Thị Minh Khai",
            "class_name": "11B3",
            "profile_data": {"grade": 11, "city": "TP. Hồ Chí Minh", "gpa": 8.2, "interests": ["truyền thông", "tâm lý học"], "counseling_priority": "xác thực nguyện vọng xã hội"},
            "label": ("social", "Xã hội"),
            "confidence": 0.66,
            "warnings": [],
        },
        {
            "student_code": "DN-12C1-2404",
            "full_name": "Phạm Quốc Bảo",
            "school_name": "THPT Phan Châu Trinh",
            "class_name": "12C1",
            "profile_data": {"grade": 12, "city": "Đà Nẵng", "gpa": 7.1, "interests": ["kế toán", "hành chính"], "counseling_priority": "cần kiểm tra động lực học tập"},
            "label": ("clerical_office", "Nghiệp vụ"),
            "confidence": 0.52,
            "warnings": ["low_confidence"],
        },
        {
            "student_code": "CT-12A2-2405",
            "full_name": "Võ Khánh Linh",
            "school_name": "THPT Châu Văn Liêm",
            "class_name": "12A2",
            "profile_data": {"grade": 12, "city": "Cần Thơ", "gpa": 8.9, "interests": ["robotics", "vật lý"], "counseling_priority": "tìm ngành kỹ thuật phù hợp"},
            "label": ("engineering_technology", "Kĩ thuật, công nghệ"),
            "confidence": 0.91,
            "warnings": [],
        },
        {
            "student_code": "HP-11A4-2406",
            "full_name": "Đỗ Nhật Nam",
            "school_name": "THPT Trần Phú",
            "class_name": "11A4",
            "profile_data": {"grade": 11, "city": "Hải Phòng", "gpa": 7.4, "interests": ["bán hàng", "phân tích số liệu"], "counseling_priority": "chọn tổ hợp môn lớp 12"},
            "label": ("management", "Quản lý"),
            "confidence": 0.58,
            "warnings": ["ambiguous_top_classes"],
        },
        {
            "student_code": "BD-12B1-2407",
            "full_name": "Hoàng Mai Chi",
            "school_name": "THPT Võ Minh Đức",
            "class_name": "12B1",
            "profile_data": {"grade": 12, "city": "Bình Dương", "gpa": 8.0, "interests": ["giáo dục", "công tác xã hội"], "counseling_priority": "định hướng ngành xã hội"},
            "label": ("social", "Xã hội"),
            "confidence": 0.79,
            "warnings": [],
        },
        {
            "student_code": "QNG-12C2-2408",
            "full_name": "Bùi Tuấn Kiệt",
            "school_name": "THPT Lê Khiết",
            "class_name": "12C2",
            "profile_data": {"grade": 12, "city": "Quảng Ngãi", "gpa": 6.9, "interests": ["văn phòng", "sổ sách"], "counseling_priority": "cần kế hoạch cải thiện điểm"},
            "label": ("clerical_office", "Nghiệp vụ"),
            "confidence": 0.49,
            "warnings": ["low_confidence", "ambiguous_top_classes"],
        },
        {
            "student_code": "HUE-11D1-2409",
            "full_name": "Ngô Hải Yến",
            "school_name": "THPT Hai Bà Trưng",
            "class_name": "11D1",
            "profile_data": {"grade": 11, "city": "Huế", "gpa": 8.4, "interests": ["thiết kế nội dung", "ngoại ngữ"], "counseling_priority": "khám phá truyền thông và giáo dục"},
            "label": ("social", "Xã hội"),
            "confidence": 0.62,
            "warnings": [],
        },
        {
            "student_code": "HN-12A3-2410",
            "full_name": "Phan Đức Long",
            "school_name": "THPT Việt Đức",
            "class_name": "12A3",
            "profile_data": {"grade": 12, "city": "Hà Nội", "gpa": 8.1, "interests": ["data", "kinh tế"], "counseling_priority": "phân vân data và tài chính"},
            "label": ("engineering_technology", "Kĩ thuật, công nghệ"),
            "confidence": 0.57,
            "warnings": ["ambiguous_top_classes"],
        },
        {
            "student_code": "HCM-12D4-2411",
            "full_name": "Đặng Bảo Ngọc",
            "school_name": "THPT Gia Định",
            "class_name": "12D4",
            "profile_data": {"grade": 12, "city": "TP. Hồ Chí Minh", "gpa": 8.7, "interests": ["marketing", "thương mại điện tử"], "counseling_priority": "lộ trình quản trị - marketing"},
            "label": ("management", "Quản lý"),
            "confidence": 0.82,
            "warnings": [],
        },
        {
            "student_code": "NA-11C3-2412",
            "full_name": "Lương Quốc Khánh",
            "school_name": "THPT Huỳnh Thúc Kháng",
            "class_name": "11C3",
            "profile_data": {"grade": 11, "city": "Nghệ An", "gpa": 7.2, "interests": ["hồ sơ", "quy trình"], "counseling_priority": "cần trải nghiệm nghề thực tế"},
            "label": ("clerical_office", "Nghiệp vụ"),
            "confidence": 0.68,
            "warnings": [],
        },
    ]

    base_time = datetime.now(timezone.utc) - timedelta(days=10)
    feature_impacts = {
        "engineering_technology": [
            ("math_score", "Điểm Toán", 8.6, 0.31),
            ("tech_interest", "Hứng thú công nghệ", 5, 0.27),
            ("logic_activity", "Hoạt động tư duy logic", "CLB Robotics", 0.19),
        ],
        "management": [
            ("leadership", "Trải nghiệm lãnh đạo", "Ban cán sự/CLB", 0.24),
            ("business_interest", "Hứng thú kinh doanh", 5, 0.22),
            ("communication", "Giao tiếp - thuyết trình", 4, 0.18),
        ],
        "social": [
            ("social_interest", "Hứng thú hoạt động xã hội", 5, 0.28),
            ("language_score", "Điểm Ngữ văn/Ngoại ngữ", 8.2, 0.2),
            ("empathy", "Đồng cảm và lắng nghe", 4, 0.16),
        ],
        "clerical_office": [
            ("detail_orientation", "Tỉ mỉ với số liệu", 4, 0.23),
            ("office_interest", "Hứng thú nghiệp vụ văn phòng", 4, 0.2),
            ("stability_preference", "Ưu tiên môi trường ổn định", 5, 0.18),
        ],
    }

    negative_pool = [
        ("career_uncertainty", "Mức độ chắc chắn về nguyện vọng", "chưa rõ", -0.14),
        ("experience_gap", "Trải nghiệm nghề thực tế", "ít", -0.12),
        ("subject_gap", "Môn nền cần củng cố", "cần theo dõi", -0.1),
    ]

    for index, row in enumerate(demo_students):
        student = Student(
            student_code=row["student_code"],
            full_name=row["full_name"],
            school_name=row["school_name"],
            class_name=row["class_name"],
            profile_data={**row["profile_data"], "source": "realistic_demo_seed"},
            created_at=base_time + timedelta(hours=index * 6),
        )
        db.add(student)
        db.flush()

        label, label_vi = row["label"]
        confidence = float(row["confidence"])
        answers = _demo_answers(row["profile_data"], label)
        survey = SurveyResponse(
            student_id=student.id,
            template_id="career_survey_v1",
            answers=answers,
            normalized_features=answers,
            submitted_at=base_time + timedelta(days=index % 7, hours=index),
        )
        db.add(survey)
        db.flush()

        probabilities = _probabilities(label, confidence)
        prediction = PredictionResult(
            student_id=student.id,
            survey_response_id=survey.id,
            model_version_id=model.id,
            predicted_label=label,
            predicted_label_vi=label_vi,
            confidence=confidence,
            probabilities=probabilities,
            warning_flags=row["warnings"],
            input_snapshot=answers,
            created_at=survey.submitted_at + timedelta(minutes=2 + index),
        )
        db.add(prediction)
        db.flush()

        positive = [
            {"feature": feature, "display_name": display, "value": value, "impact": impact}
            for feature, display, value, impact in feature_impacts[label]
        ]
        negative = [
            {"feature": feature, "display_name": display, "value": value, "impact": impact}
            for feature, display, value, impact in negative_pool[: 2 + (index % 2)]
        ]
        db.add(
            XAIExplanation(
                prediction_result_id=prediction.id,
                method="demo_feature_importance_proxy",
                local_explanation={"positive": positive, "negative": negative},
                raw_values={"demo": True, "rank": index + 1},
                created_at=prediction.created_at + timedelta(seconds=20),
            )
        )


def _demo_answers(profile: dict, label: str) -> dict:
    grade = int(profile.get("grade", 12))
    gpa = float(profile.get("gpa", 7.5))
    base = {
        "grade": grade,
        "gpa": gpa,
        "math_interest": 4 if label == "engineering_technology" else 3,
        "technology_interest": 5 if label == "engineering_technology" else 3,
        "social_interest": 5 if label == "social" else 3,
        "management_interest": 5 if label == "management" else 3,
        "office_interest": 5 if label == "clerical_office" else 3,
        "communication_skill": 4 if label in {"social", "management"} else 3,
        "detail_orientation": 4 if label == "clerical_office" else 3,
        "career_goal": profile.get("counseling_priority", "cần tư vấn thêm"),
    }
    return base


def _probabilities(label: str, confidence: float) -> list[dict]:
    labels = [
        ("engineering_technology", "Kĩ thuật, công nghệ"),
        ("management", "Quản lý"),
        ("social", "Xã hội"),
        ("clerical_office", "Nghiệp vụ"),
    ]
    remainder = max(1 - confidence, 0)
    other_values = [round(remainder * 0.42, 3), round(remainder * 0.33, 3), round(remainder * 0.25, 3)]
    rows: list[dict] = []
    other_index = 0
    for code, label_vi in labels:
        probability = confidence if code == label else other_values[other_index]
        if code != label:
            other_index += 1
        rows.append({"label": code, "label_vi": label_vi, "probability": round(float(probability), 3)})
    return sorted(rows, key=lambda item: item["probability"], reverse=True)
