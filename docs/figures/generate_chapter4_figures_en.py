from __future__ import annotations

from pathlib import Path

from generate_chapter4_figures import (
    OUT_DIR,
    PALETTE,
    arrow,
    caption_footer,
    card,
    center_text,
    dashed_line,
    draw_wrapped,
    elbow_arrow,
    font,
    header,
    new_canvas,
    pill,
    relation,
    save,
    shadowed_round_rect,
    table_box,
    text_size,
)


def figure_architecture_en() -> None:
    width, height = 2200, 1500
    image, draw = new_canvas(width, height)
    header(
        draw,
        "Explainable Forecasting System Architecture",
        "Five deployment layers of the AI_career_guidance project: React/Vite, FastAPI, Career AI runtime, PostgreSQL/JSONB, and Docker self-hosting.",
        width,
    )

    layer_boxes = [
        (
            "1. User Layer",
            "Students submit surveys and view results; counselors monitor profiles, alerts, and XAI evidence; administrators manage users, models, and catalogs.",
            PALETTE["blue"],
            PALETTE["blue_soft"],
        ),
        (
            "2. Business Layer - FastAPI",
            "API routes, JWT/RBAC, SurveyService, PredictionService, RecommendationService, and AdminService coordinate requests and persist results.",
            PALETTE["teal"],
            PALETTE["teal_soft"],
        ),
        (
            "3. AI Model Layer",
            "Feature schema validation, value normalization, sklearn preprocessing, Hybrid XGBoost predict_proba, and local/global XAI feature impact.",
            PALETTE["purple"],
            PALETTE["purple_soft"],
        ),
        (
            "4. Database Layer",
            "PostgreSQL stores users, students, survey_responses, model_versions, prediction_results, and xai_explanations; JSONB stores AI/XAI outputs.",
            PALETTE["green"],
            PALETTE["green_soft"],
        ),
        (
            "5. Infrastructure Layer",
            "Docker Compose runs the frontend, backend, postgres, and adminer; model artifact volumes support later expansion into a separate AI service.",
            PALETTE["amber"],
            PALETTE["amber_soft"],
        ),
    ]

    y = 230
    box_h = 180
    for idx, (title, body, accent, fill) in enumerate(layer_boxes):
        card(draw, (95, y, 1540, y + box_h), title, body, accent, fill=fill, title_size=30, body_size=22)
        if idx < len(layer_boxes) - 1:
            arrow(draw, (817, y + box_h + 6), (817, y + box_h + 52), PALETTE["slate"], width=5)
        y += box_h + 70

    card(
        draw,
        (1615, 230, 2105, 492),
        "Current Stack",
        [
            "Frontend: React + TypeScript + Vite",
            "Backend: FastAPI + SQLAlchemy",
            "AI: xgb_extended_best_v2",
            "DB deployment: PostgreSQL 16",
        ],
        PALETTE["blue"],
        fill=PALETTE["paper"],
        title_size=28,
        body_size=21,
    )
    card(
        draw,
        (1615, 540, 2105, 805),
        "Main Contract",
        [
            "POST /api/v1/predictions",
            "Output: label, confidence, probabilities, warning_flags, explanation",
            "Traceable by student, survey, and model version",
        ],
        PALETTE["teal"],
        fill=PALETTE["paper"],
        title_size=28,
        body_size=21,
    )
    card(
        draw,
        (1615, 850, 2105, 1115),
        "Active Model",
        [
            "Version: xgb_extended_best_v2",
            "Feature set: notebook_top_45_v1",
            "4 classes: Engineering, Social, Management, Clerical",
        ],
        PALETTE["purple"],
        fill=PALETTE["paper"],
        title_size=28,
        body_size=21,
    )
    card(
        draw,
        (1615, 1160, 2105, 1340),
        "Counseling Principle",
        "The system provides early forecasting evidence; it does not replace teachers or career counselors.",
        PALETTE["red"],
        fill=PALETTE["red_soft"],
        title_size=28,
        body_size=22,
    )

    caption_footer(
        draw,
        width,
        height,
        "Based on docs/07_SYSTEM_ARCHITECTURE.md, backend/app/services/prediction_service.py, and docker-compose.yml.",
    )
    save(image, "figure_4_1_system_architecture_5_layers_en.png")


def figure_workflow_en() -> None:
    width, height = 2400, 1780
    image, draw = new_canvas(width, height)
    header(
        draw,
        "Online Prediction Workflow and JSON Response",
        "Sequence flow from a web action to FastAPI, PostgreSQL, AI runtime, XAI generation, and the final result displayed to students or counselors.",
        width,
    )

    actors = [
        ("User", 170, PALETTE["blue"]),
        ("Frontend\nReact/Vite", 480, PALETTE["blue"]),
        ("FastAPI\nBackend", 810, PALETTE["teal"]),
        ("Auth/RBAC", 1120, PALETTE["teal"]),
        ("PostgreSQL", 1430, PALETTE["green"]),
        ("AI Runtime\nHXAIB-XGB", 1760, PALETTE["purple"]),
        ("XAI Reports", 2090, PALETTE["amber"]),
    ]
    top_y = 235
    bottom_y = 1460
    for label, x, accent in actors:
        shadowed_round_rect(draw, (x - 115, top_y, x + 115, top_y + 88), 22, PALETTE["paper"])
        for i, line in enumerate(label.split("\n")):
            center_text(draw, (x, top_y + 32 + i * 29), line, font(23 if i == 0 else 20, bold=i == 0), PALETTE["ink"])
        draw.rectangle((x - 115, top_y, x - 100, top_y + 88), fill=accent)
        dashed_line(draw, (x, top_y + 100), (x, bottom_y), color="#B8C7D9", width=3)

    def seq(y: int, start_idx: int, end_idx: int, text: str, color: str = PALETTE["slate"]) -> None:
        sx = actors[start_idx][1]
        ex = actors[end_idx][1]
        if sx < ex:
            arrow(draw, (sx + 108, y), (ex - 108, y), color=color, width=4, head=18)
            tx = sx + 128
        else:
            arrow(draw, (sx - 108, y), (ex + 108, y), color=color, width=4, head=18)
            tx = ex + 128
        draw.text((tx, y - 34), text, font=font(20, bold=True), fill=color)

    y = 405
    seq(y, 0, 1, "Enter profile / submit prediction request", PALETTE["blue"])
    y += 95
    seq(y, 1, 2, "POST /api/v1/predictions", PALETTE["blue"])
    y += 95
    seq(y, 2, 3, "Validate JWT, role, and access rights", PALETTE["teal"])
    y += 72
    seq(y, 3, 2, "Allow or reject", PALETTE["teal"])
    y += 92
    seq(y, 2, 4, "Fetch student, survey_response, active model", PALETTE["green"])
    y += 72
    seq(y, 4, 2, "Return profile + features + model_version", PALETTE["green"])
    y += 95
    seq(y, 2, 5, "predict(features)", PALETTE["purple"])

    draw.rounded_rectangle((1640, y + 36, 1885, y + 112), radius=20, fill=PALETTE["purple_soft"], outline=PALETTE["purple"], width=2)
    center_text(draw, (1762, y + 63), "Validate + normalize", font(19, bold=True), PALETTE["purple"])
    center_text(draw, (1762, y + 91), "preprocess + predict_proba", font(18), PALETTE["slate"])
    y += 135
    seq(y, 5, 6, "Generate local explanation: top feature impact", PALETTE["amber"])
    y += 72
    seq(y, 6, 5, "positive/negative factors", PALETTE["amber"])
    y += 95
    seq(y, 5, 2, "Prediction payload: label, probability, warning, XAI", PALETTE["purple"])
    y += 95
    seq(y, 2, 4, "Persist prediction_results + xai_explanations", PALETTE["green"])
    y += 78
    seq(y, 2, 1, "JSON result", PALETTE["blue"])
    y += 78
    seq(y, 1, 0, "Display label, probabilities, XAI, recommendation", PALETTE["blue"])

    card(
        draw,
        (120, 1515, 825, 1705),
        "Control Gate",
        "The backend coordinates authentication, request normalization, AI calls, persistence, and a stable frontend contract.",
        PALETTE["teal"],
        fill=PALETTE["paper"],
        title_size=24,
        body_size=19,
    )
    card(
        draw,
        (905, 1515, 1605, 1705),
        "Confidence Warning",
        "low_confidence when confidence < 0.55; ambiguous_top_classes when the top-2 margin < 0.10.",
        PALETTE["red"],
        fill=PALETTE["red_soft"],
        title_size=24,
        body_size=19,
    )
    card(
        draw,
        (1685, 1515, 2280, 1705),
        "Traceability",
        "Each result is linked to student_id, survey_response_id, model_version, input_snapshot, and explanation.",
        PALETTE["green"],
        fill=PALETTE["paper"],
        title_size=24,
        body_size=19,
    )

    save(image, "figure_4_2_online_prediction_workflow_en.png")


def figure_ai_pipeline_en() -> None:
    width, height = 2200, 1350
    image, draw = new_canvas(width, height)
    header(
        draw,
        "AI Model Layer Pipeline: HXAIB-XGB and XAI",
        "The deployed ai/career_ai pipeline: schema validation, preprocessing, XGBoost, 4-class probabilities, confidence warnings, and explanatory feature impact.",
        width,
    )

    steps = [
        ("Input JSON", "45 survey/profile features\nstudent_id + feature_set_version", PALETTE["blue"], PALETTE["blue_soft"]),
        ("Normalization", "Unicode normalization\nmissing/unknown safe", PALETTE["teal"], PALETTE["teal_soft"]),
        ("Feature Schema", "Stable order from feature_schema.json\nnot from request order", PALETTE["green"], PALETTE["green_soft"]),
        ("Preprocessing", "SimpleImputer + OrdinalEncoder\nsklearn ColumnTransformer", PALETTE["amber"], PALETTE["amber_soft"]),
        ("Hybrid XGBoost", "XGBClassifier\n120 trees, max_depth=4", PALETTE["purple"], PALETTE["purple_soft"]),
        ("Output Contract", "label + probabilities\nconfidence + warning_flags", PALETTE["red"], PALETTE["red_soft"]),
    ]
    start_x = 90
    y = 300
    box_w = 315
    box_h = 205
    gap = 42
    for idx, (title, body, accent, fill) in enumerate(steps):
        x = start_x + idx * (box_w + gap)
        card(draw, (x, y, x + box_w, y + box_h), title, body, accent, fill=fill, title_size=25, body_size=19, radius=24)
        if idx < len(steps) - 1:
            arrow(draw, (x + box_w + 8, y + box_h // 2), (x + box_w + gap - 8, y + box_h // 2), PALETTE["slate"], width=4)

    shadowed_round_rect(draw, (130, 585, 2070, 760), 28, PALETTE["paper"])
    draw.text((165, 620), "Active Model Artifact", font=font(29, bold=True), fill=PALETTE["ink"])
    artifact_pills = [
        ("pipeline.joblib", PALETTE["purple_soft"], PALETTE["purple"]),
        ("manifest.json", PALETTE["blue_soft"], PALETTE["blue"]),
        ("feature_schema.json", PALETTE["green_soft"], PALETTE["green"]),
        ("metrics.json", PALETTE["amber_soft"], PALETTE["amber"]),
        ("feature_ranking.csv", PALETTE["teal_soft"], PALETTE["teal"]),
    ]
    x = 610
    for text, fill, outline in artifact_pills:
        box = pill(draw, (x, 618), text, fill, outline, size=20)
        x = box[2] + 18
    draw.text((165, 682), "Active model: xgb_extended_best_v2 | Feature set: notebook_top_45_v1 | Label policy: four_class", font=font(22), fill=PALETTE["slate"])

    card(
        draw,
        (130, 835, 695, 1112),
        "Local XAI",
        [
            "Returns the top 5 factors that increase or decrease the prediction for each student.",
            "Current implementation: feature_importance_proxy; designed to be replaced by SHAP.",
        ],
        PALETTE["amber"],
        fill=PALETTE["amber_soft"],
        title_size=28,
        body_size=21,
    )
    card(
        draw,
        (815, 835, 1380, 1112),
        "Global XAI",
        [
            "feature_ranking.csv stores mutual information ranking.",
            "Top features include guidance-based occupation, listening/writing skills, engineering interest, and related factors.",
        ],
        PALETTE["teal"],
        fill=PALETTE["teal_soft"],
        title_size=28,
        body_size=21,
    )
    card(
        draw,
        (1500, 835, 2070, 1112),
        "Artifact Performance",
        [
            "Accuracy: 76.95%",
            "Weighted F1: 74.74%",
            "Macro F1: 58.89%",
            "CV accuracy mean: 73.06%",
        ],
        PALETTE["purple"],
        fill=PALETTE["purple_soft"],
        title_size=28,
        body_size=22,
    )
    arrow(draw, (1760, 505), (1760, 585), PALETTE["purple"], width=5)
    elbow_arrow(draw, [(1760, 760), (1760, 800), (415, 800), (415, 835)], PALETTE["amber"], width=4)
    elbow_arrow(draw, [(1760, 760), (1760, 805), (1098, 805), (1098, 835)], PALETTE["teal"], width=4)
    elbow_arrow(draw, [(1760, 760), (1760, 835)], PALETTE["purple"], width=4)

    caption_footer(
        draw,
        width,
        height,
        "Metrics are taken from ai/artifacts/xgb_extended_best_v2/manifest.json and metrics.json.",
    )
    save(image, "figure_4_3_ai_xai_pipeline_en.png")


def figure_database_en() -> None:
    width, height = 2200, 1600
    image, draw = new_canvas(width, height)
    header(
        draw,
        "Database Design: Hybrid Relational - JSONB",
        "The database combines relational keys for core records and JSONB for surveys, probabilities, model configuration, logs, and XAI explanations.",
        width,
    )

    users = (110, 255, 535, 505)
    students = (110, 645, 535, 965)
    surveys = (690, 255, 1135, 575)
    models = (690, 745, 1135, 1092)
    predictions = (1290, 390, 1745, 820)
    xai = (1290, 955, 1745, 1260)
    ops = (1840, 565, 2100, 915)

    table_box(
        draw,
        users,
        "users",
        [("id PK", False), ("email UNIQUE", False), ("password_hash", False), ("full_name", False), ("role", False), ("is_active", False)],
        PALETTE["blue"],
    )
    table_box(
        draw,
        students,
        "students",
        [("id PK", False), ("user_id FK", False), ("student_code", False), ("full_name", False), ("school/class", False), ("profile_data", True), ("created_at", False)],
        PALETTE["teal"],
    )
    table_box(
        draw,
        surveys,
        "survey_responses",
        [("id PK", False), ("student_id FK", False), ("template_id", False), ("answers", True), ("normalized_features", True), ("submitted_by FK", False), ("submitted_at", False)],
        PALETTE["green"],
    )
    table_box(
        draw,
        models,
        "model_versions",
        [("id PK", False), ("version UNIQUE", False), ("artifact_uri", False), ("label_mapping", True), ("metrics", True), ("config", True), ("global_explanation", True), ("is_active", False)],
        PALETTE["purple"],
    )
    table_box(
        draw,
        predictions,
        "prediction_results",
        [("id PK", False), ("student_id FK", False), ("survey_response_id FK", False), ("model_version_id FK", False), ("predicted_label_vi", False), ("confidence", False), ("probabilities", True), ("warning_flags", True), ("input_snapshot", True)],
        PALETTE["red"],
    )
    table_box(
        draw,
        xai,
        "xai_explanations",
        [("id PK", False), ("prediction_result_id FK", False), ("method", False), ("local_explanation", True), ("raw_values", True), ("created_at", False)],
        PALETTE["amber"],
    )
    table_box(
        draw,
        ops,
        "operation logs",
        [("inference status", False), ("latency_ms", False), ("request_id", False), ("error_detail", True), ("training metadata", True), ("audit/export", False)],
        PALETTE["slate"],
    )

    relation(draw, (535, 385), (110, 745), "1 - n")
    relation(draw, (535, 805), (690, 415), "1 - n")
    relation(draw, (535, 835), (1290, 555), "1 - n")
    relation(draw, (1135, 430), (1290, 595), "used for")
    relation(draw, (1135, 925), (1290, 655), "generated by")
    relation(draw, (1517, 820), (1517, 955), "1 - 1")
    relation(draw, (1745, 625), (1840, 735), "trace")

    card(
        draw,
        (110, 1180, 1135, 1358),
        "Design Rationale",
        "Core data uses SQL constraints for consistency, while changing analytical payloads are stored in JSONB without adding a separate NoSQL database.",
        PALETTE["green"],
        fill=PALETTE["green_soft"],
        title_size=26,
        body_size=21,
    )
    card(
        draw,
        (1215, 1305, 2100, 1488),
        "Project Deployment",
        "Docker Compose uses PostgreSQL 16; local backend development defaults to SQLite while keeping the same SQLAlchemy boundaries.",
        PALETTE["blue"],
        fill=PALETTE["blue_soft"],
        title_size=25,
        body_size=20,
    )

    save(image, "figure_4_4_database_hybrid_jsonb_en.png")


def figure_lifecycle_en() -> None:
    width, height = 2200, 1350
    image, draw = new_canvas(width, height)
    header(
        draw,
        "Data, Model, and Traceability Lifecycle",
        "Batch training is separated from user requests, while versioned artifacts support comparison, retraining, validation, and auditability.",
        width,
    )

    stages = [
        ("Data Store", "student profiles\nsurvey answers\nraw dataset", PALETTE["blue"], PALETTE["blue_soft"]),
        ("Preprocess", "cleaning\nnormalize\nmissing values\nfeature order", PALETTE["teal"], PALETTE["teal_soft"]),
        ("Processed Store", "normalized_features\nfeature snapshots\naugmented data", PALETTE["green"], PALETTE["green_soft"]),
        ("Train / Select", "candidate features: 133\nused rows: 1214\nselected: top 45", PALETTE["amber"], PALETTE["amber_soft"]),
        ("Model Registry", "pipeline.joblib\nmanifest\nmetrics\nactive flag", PALETTE["purple"], PALETTE["purple_soft"]),
        ("Online Inference", "predict_proba\nwarning_flags\nlocal XAI", PALETTE["red"], PALETTE["red_soft"]),
    ]

    y = 330
    x0 = 90
    w = 310
    h = 215
    gap = 46
    for idx, (title, body, accent, fill) in enumerate(stages):
        x = x0 + idx * (w + gap)
        card(draw, (x, y, x + w, y + h), title, body, accent, fill=fill, title_size=25, body_size=20, radius=24)
        if idx < len(stages) - 1:
            arrow(draw, (x + w + 6, y + h // 2), (x + w + gap - 6, y + h // 2), PALETTE["slate"], width=4)

    card(
        draw,
        (115, 690, 670, 940),
        "Persisted Evidence",
        [
            "input_snapshot for each request",
            "survey_response_id and student_id",
            "probabilities + confidence",
            "xai_explanations + raw_values",
        ],
        PALETTE["green"],
        fill=PALETTE["paper"],
        title_size=28,
        body_size=21,
    )
    card(
        draw,
        (835, 690, 1365, 940),
        "Model Evaluation",
        [
            "Accuracy 76.95%",
            "Weighted F1 74.74%",
            "Macro F1 58.89%",
            "Confusion matrix and classification report",
        ],
        PALETTE["purple"],
        fill=PALETTE["paper"],
        title_size=28,
        body_size=21,
    )
    card(
        draw,
        (1530, 690, 2075, 940),
        "Operational Monitoring",
        [
            "latency_ms, status, error_detail",
            "low confidence rate",
            "label distribution over time",
            "feature drift on important features",
        ],
        PALETTE["red"],
        fill=PALETTE["paper"],
        title_size=28,
        body_size=21,
    )

    arrow(draw, (1800, 940), (1800, 1075), PALETTE["red"], width=5)
    elbow_arrow(draw, [(1800, 1075), (1020, 1075), (1020, 940)], PALETTE["purple"], width=5)
    center_text(draw, (1405, 1043), "scheduled retraining or drift-triggered retraining", font(22, bold=True), PALETTE["slate"])

    shadowed_round_rect(draw, (190, 1095, 2010, 1235), 28, PALETTE["slate_soft"], shadow=False)
    draw.text((230, 1131), "Operational Rule", font=font(28, bold=True), fill=PALETTE["ink"])
    draw_wrapped(
        draw,
        (570, 1128),
        "Training does not run inside user requests. Old model versions are not overwritten; new versions are registered and activated only after validation.",
        font(24),
        PALETTE["slate"],
        1360,
        line_gap=8,
    )

    save(image, "figure_4_5_data_model_lifecycle_en.png")


def figure_decision_support_en() -> None:
    width, height = 2200, 1350
    image, draw = new_canvas(width, height)
    header(
        draw,
        "Early Academic Decision Support System",
        "The same prediction contract is interpreted differently for students, career counselors, and administrators to improve transparency and actionability.",
        width,
    )

    shadowed_round_rect(draw, (770, 330, 1430, 735), 34, PALETTE["paper"])
    draw.text((825, 380), "Prediction Contract", font=font(36, bold=True), fill=PALETTE["ink"])
    result_items = [
        ("predicted_label_vi", "Predicted career group"),
        ("probabilities", "Probabilities across 4 groups"),
        ("confidence", "Confidence score"),
        ("warning_flags", "Counseling attention flags"),
        ("explanation", "Positive/negative feature factors"),
    ]
    y = 448
    for key, desc in result_items:
        pill(draw, (825, y), key, PALETTE["blue_soft"], PALETTE["blue"], size=18)
        draw.text((1075, y + 7), desc, font=font(20), fill=PALETTE["slate"])
        y += 54

    roles = [
        (
            "Student",
            (105, 290, 610, 585),
            PALETTE["blue"],
            PALETTE["blue_soft"],
            ["View the currently suitable group", "Inspect probabilities and factors", "Use learning suggestions for discussion"],
        ),
        (
            "Teacher / Counselor",
            (105, 710, 610, 1050),
            PALETTE["teal"],
            PALETTE["teal_soft"],
            ["Filter low-confidence students", "Review prediction history and XAI", "Record counseling context before advising"],
        ),
        (
            "Administrator",
            (1590, 290, 2095, 585),
            PALETTE["purple"],
            PALETTE["purple_soft"],
            ["Manage accounts and roles", "Monitor model_versions", "Inspect aggregate statistics and label distribution"],
        ),
        (
            "Safety Mechanism",
            (1590, 710, 2095, 1050),
            PALETTE["red"],
            PALETTE["red_soft"],
            ["Avoid absolute conclusions", "Flag low confidence / ambiguity", "Keep human counselors in the decision loop"],
        ),
    ]

    for title, box, accent, fill, bullets in roles:
        card(draw, box, title, bullets, accent, fill=fill, title_size=29, body_size=21)

    arrow(draw, (610, 438), (770, 480), PALETTE["blue"], width=5)
    arrow(draw, (610, 880), (770, 610), PALETTE["teal"], width=5)
    arrow(draw, (1590, 438), (1430, 480), PALETTE["purple"], width=5)
    arrow(draw, (1590, 880), (1430, 610), PALETTE["red"], width=5)

    shadowed_round_rect(draw, (760, 830, 1440, 1075), 30, PALETTE["green_soft"], outline=PALETTE["green"])
    center_text(draw, (1100, 885), "Final Counseling Decision", font(32, bold=True), PALETTE["ink"])
    draw_wrapped(
        draw,
        (830, 935),
        "The counselor compares model predictions, XAI evidence, student preference, family context, and academic ability before providing guidance.",
        font(24),
        PALETTE["slate"],
        550,
        line_gap=8,
    )
    arrow(draw, (1100, 735), (1100, 830), PALETTE["green"], width=5)

    card(
        draw,
        (270, 1155, 1930, 1255),
        "Deployment Message",
        "The system shifts career orientation from intuition-only practice toward data-informed guidance while preserving the human decision role in education.",
        PALETTE["green"],
        fill=PALETTE["paper"],
        title_size=25,
        body_size=20,
    )

    save(image, "figure_4_6_decision_support_roles_en.png")


def captions_en() -> None:
    content = """# Suggested English Figures for Chapter 4

| File | Suggested placement | Suggested caption |
| --- | --- | --- |
| `figure_4_1_system_architecture_5_layers_en.png` | After the five-layer description in Section 4.1 | Figure 4.1. Five-layer architecture of the proposed explainable career-group forecasting system. |
| `figure_4_2_online_prediction_workflow_en.png` | In Section 4.2 System Workflow | Figure 4.2. Online prediction sequence from frontend to backend, database, AI runtime, and XAI reporting. |
| `figure_4_3_ai_xai_pipeline_en.png` | After the AI Model Layer description in Section 4.1 or at the start of Section 4.2 | Figure 4.3. HXAIB-XGB pipeline for probabilistic inference and explanatory evidence generation. |
| `figure_4_4_database_hybrid_jsonb_en.png` | In Section 4.3 System Database | Figure 4.4. Hybrid Relational-JSONB database design for core data and flexible AI/XAI analytical outputs. |
| `figure_4_5_data_model_lifecycle_en.png` | At the end of Section 4.3 or after the retraining/traceability paragraph | Figure 4.5. Data, model, and traceability lifecycle of the proposed system. |
| `figure_4_6_decision_support_roles_en.png` | At the end of Section 4.1 to emphasize decision support | Figure 4.6. Role-specific use of prediction and explanation outputs for early academic decision support. |
"""
    (OUT_DIR / "figure_captions_en.md").write_text(content, encoding="utf-8")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    figure_architecture_en()
    figure_workflow_en()
    figure_ai_pipeline_en()
    figure_database_en()
    figure_lifecycle_en()
    figure_decision_support_en()
    captions_en()


if __name__ == "__main__":
    main()
