from __future__ import annotations

from math import atan2, cos, sin
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


OUT_DIR = Path(__file__).resolve().parent

FONT_REGULAR = Path("C:/Windows/Fonts/segoeui.ttf")
FONT_BOLD = Path("C:/Windows/Fonts/segoeuib.ttf")
FONT_ITALIC = Path("C:/Windows/Fonts/segoeuii.ttf")

PALETTE = {
    "bg": "#F6F8FB",
    "paper": "#FFFFFF",
    "ink": "#102033",
    "muted": "#5C6B7A",
    "line": "#C8D3E1",
    "blue": "#276EF1",
    "blue_soft": "#E8F0FF",
    "teal": "#1CA7A8",
    "teal_soft": "#E6F7F7",
    "green": "#2F8F5B",
    "green_soft": "#E7F6EE",
    "amber": "#F2A900",
    "amber_soft": "#FFF4D7",
    "red": "#C84242",
    "red_soft": "#FDECEC",
    "purple": "#6F42C1",
    "purple_soft": "#F1EAFB",
    "slate": "#394B5A",
    "slate_soft": "#EEF3F7",
}


def font(size: int, bold: bool = False, italic: bool = False) -> ImageFont.FreeTypeFont:
    path = FONT_BOLD if bold else FONT_ITALIC if italic else FONT_REGULAR
    if path.exists():
        return ImageFont.truetype(str(path), size=size)
    return ImageFont.load_default()


def text_size(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.FreeTypeFont) -> tuple[int, int]:
    if not text:
        return 0, 0
    bbox = draw.textbbox((0, 0), text, font=fnt)
    return bbox[2] - bbox[0], bbox[3] - bbox[1]


def wrap_text(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.FreeTypeFont, max_width: int) -> list[str]:
    lines: list[str] = []
    for paragraph in text.split("\n"):
        words = paragraph.split()
        if not words:
            lines.append("")
            continue
        current = words[0]
        for word in words[1:]:
            candidate = f"{current} {word}"
            if text_size(draw, candidate, fnt)[0] <= max_width:
                current = candidate
            else:
                lines.append(current)
                current = word
        lines.append(current)
    return lines


def draw_wrapped(
    draw: ImageDraw.ImageDraw,
    xy: tuple[int, int],
    text: str,
    fnt: ImageFont.FreeTypeFont,
    fill: str,
    max_width: int,
    line_gap: int = 8,
) -> int:
    x, y = xy
    line_height = text_size(draw, "Ag", fnt)[1] + line_gap
    for line in wrap_text(draw, text, fnt, max_width):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += line_height
    return y


def center_text(
    draw: ImageDraw.ImageDraw,
    center: tuple[int, int],
    text: str,
    fnt: ImageFont.FreeTypeFont,
    fill: str,
) -> None:
    width, height = text_size(draw, text, fnt)
    draw.text((center[0] - width / 2, center[1] - height / 2), text, font=fnt, fill=fill)


def new_canvas(width: int = 2200, height: int = 1400) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    image = Image.new("RGB", (width, height), PALETTE["bg"])
    draw = ImageDraw.Draw(image)
    return image, draw


def header(draw: ImageDraw.ImageDraw, title: str, subtitle: str, width: int) -> None:
    draw.text((80, 52), title, font=font(48, bold=True), fill=PALETTE["ink"])
    draw_wrapped(draw, (82, 122), subtitle, font(24), PALETTE["muted"], width - 164, line_gap=7)
    draw.line((80, 178, width - 80, 178), fill=PALETTE["line"], width=2)


def shadowed_round_rect(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    radius: int,
    fill: str,
    outline: str = PALETTE["line"],
    shadow: bool = True,
    width: int = 2,
) -> None:
    x1, y1, x2, y2 = box
    if shadow:
        draw.rounded_rectangle((x1 + 8, y1 + 10, x2 + 8, y2 + 10), radius=radius, fill="#DDE5EF")
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def card(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    title: str,
    body: list[str] | str,
    accent: str,
    fill: str = PALETTE["paper"],
    title_size: int = 27,
    body_size: int = 21,
    radius: int = 28,
) -> None:
    shadowed_round_rect(draw, box, radius, fill)
    x1, y1, x2, y2 = box
    draw.rounded_rectangle((x1, y1, x1 + 16, y2), radius=radius, fill=accent)
    pad = 34
    y = y1 + 26
    draw_wrapped(draw, (x1 + pad, y), title, font(title_size, bold=True), PALETTE["ink"], x2 - x1 - pad - 24, line_gap=5)
    y += text_size(draw, "Ag", font(title_size, bold=True))[1] + 22
    lines = [body] if isinstance(body, str) else body
    for line in lines:
        y = draw_wrapped(draw, (x1 + pad, y), line, font(body_size), PALETTE["slate"], x2 - x1 - pad - 28, line_gap=6)
        y += 8


def pill(
    draw: ImageDraw.ImageDraw,
    xy: tuple[int, int],
    text: str,
    fill: str,
    outline: str,
    txt: str = PALETTE["ink"],
    size: int = 20,
) -> tuple[int, int, int, int]:
    fnt = font(size, bold=True)
    tw, th = text_size(draw, text, fnt)
    x, y = xy
    box = (x, y, x + tw + 28, y + th + 18)
    draw.rounded_rectangle(box, radius=18, fill=fill, outline=outline, width=2)
    draw.text((x + 14, y + 8), text, font=fnt, fill=txt)
    return box


def arrow(
    draw: ImageDraw.ImageDraw,
    start: tuple[int, int],
    end: tuple[int, int],
    color: str = PALETTE["slate"],
    width: int = 5,
    head: int = 20,
) -> None:
    draw.line((start, end), fill=color, width=width)
    angle = atan2(end[1] - start[1], end[0] - start[0])
    p1 = end
    p2 = (
        end[0] - head * cos(angle) + head * 0.55 * sin(angle),
        end[1] - head * sin(angle) - head * 0.55 * cos(angle),
    )
    p3 = (
        end[0] - head * cos(angle) - head * 0.55 * sin(angle),
        end[1] - head * sin(angle) + head * 0.55 * cos(angle),
    )
    draw.polygon((p1, p2, p3), fill=color)


def elbow_arrow(
    draw: ImageDraw.ImageDraw,
    points: list[tuple[int, int]],
    color: str = PALETTE["slate"],
    width: int = 5,
) -> None:
    for idx in range(len(points) - 2):
        draw.line((points[idx], points[idx + 1]), fill=color, width=width)
    arrow(draw, points[-2], points[-1], color=color, width=width)


def dashed_line(
    draw: ImageDraw.ImageDraw,
    start: tuple[int, int],
    end: tuple[int, int],
    color: str = PALETTE["line"],
    width: int = 3,
    dash: int = 16,
    gap: int = 12,
) -> None:
    x1, y1 = start
    x2, y2 = end
    length = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
    if length == 0:
        return
    ux, uy = (x2 - x1) / length, (y2 - y1) / length
    distance = 0
    while distance < length:
        seg_start = (x1 + ux * distance, y1 + uy * distance)
        seg_end = (x1 + ux * min(distance + dash, length), y1 + uy * min(distance + dash, length))
        draw.line((seg_start, seg_end), fill=color, width=width)
        distance += dash + gap


def caption_footer(draw: ImageDraw.ImageDraw, width: int, height: int, text: str) -> None:
    draw.line((80, height - 82, width - 80, height - 82), fill=PALETTE["line"], width=2)
    draw_wrapped(draw, (82, height - 62), text, font(19, italic=True), PALETTE["muted"], width - 164, line_gap=5)


def save(image: Image.Image, name: str) -> None:
    path = OUT_DIR / name
    image.save(path, dpi=(200, 200), optimize=True)


def figure_architecture() -> None:
    width, height = 2200, 1500
    image, draw = new_canvas(width, height)
    header(
        draw,
        "Kiến trúc hệ thống dự báo có khả năng giải thích",
        "Năm lớp triển khai của dự án AI_career_guidance: React/Vite, FastAPI, Career AI runtime, PostgreSQL/JSONB và Docker self-host.",
        width,
    )

    layer_boxes = [
        (
            "1. User Layer",
            "Học sinh nhập khảo sát và xem kết quả; cố vấn theo dõi hồ sơ, cảnh báo và XAI; quản trị viên quản lý người dùng, model và danh mục.",
            PALETTE["blue"],
            PALETTE["blue_soft"],
        ),
        (
            "2. Business Layer - FastAPI",
            "API routes, JWT/RBAC, SurveyService, PredictionService, RecommendationService, AdminService; điều phối request và lưu kết quả.",
            PALETTE["teal"],
            PALETTE["teal_soft"],
        ),
        (
            "3. AI Model Layer",
            "Feature schema validator, normalize, sklearn preprocessing, Hybrid XGBoost predict_proba, XAI local/global feature impact.",
            PALETTE["purple"],
            PALETTE["purple_soft"],
        ),
        (
            "4. Database Layer",
            "PostgreSQL lưu users, students, survey_responses, model_versions, prediction_results, xai_explanations; JSONB cho output AI/XAI.",
            PALETTE["green"],
            PALETTE["green_soft"],
        ),
        (
            "5. Infrastructure Layer",
            "Docker Compose chạy frontend, backend, postgres, adminer; model artifact volume và cơ chế mở rộng sang AI service riêng khi cần.",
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
        "Stack hiện có",
        [
            "Frontend: React + TypeScript + Vite",
            "Backend: FastAPI + SQLAlchemy",
            "AI: xgb_extended_best_v2",
            "DB triển khai: PostgreSQL 16",
        ],
        PALETTE["blue"],
        fill=PALETTE["paper"],
        title_size=28,
        body_size=21,
    )
    card(
        draw,
        (1615, 540, 2105, 805),
        "Contract chính",
        [
            "POST /api/v1/predictions",
            "Output: label, confidence, probabilities, warning_flags, explanation",
            "Truy vết theo student, survey, model version",
        ],
        PALETTE["teal"],
        fill=PALETTE["paper"],
        title_size=28,
        body_size=21,
    )
    card(
        draw,
        (1615, 850, 2105, 1115),
        "Model active",
        [
            "Version: xgb_extended_best_v2",
            "Feature set: notebook_top_45_v1",
            "4 nhóm: Kĩ thuật, Xã hội, Quản lý, Nghiệp vụ",
        ],
        PALETTE["purple"],
        fill=PALETTE["paper"],
        title_size=28,
        body_size=21,
    )
    card(
        draw,
        (1615, 1160, 2105, 1340),
        "Nguyên tắc tư vấn",
        "Hệ thống cung cấp bằng chứng dự báo sớm, không thay thế quyết định của giáo viên/cố vấn.",
        PALETTE["red"],
        fill=PALETTE["red_soft"],
        title_size=28,
        body_size=22,
    )

    caption_footer(
        draw,
        width,
        height,
        "Nguồn bám theo docs/07_SYSTEM_ARCHITECTURE.md, backend/app/services/prediction_service.py và docker-compose.yml.",
    )
    save(image, "figure_4_1_system_architecture_5_layers.png")


def figure_workflow() -> None:
    width, height = 2400, 1780
    image, draw = new_canvas(width, height)
    header(
        draw,
        "Workflow dự đoán trực tuyến và phản hồi JSON",
        "Luồng sequence từ thao tác trên web đến FastAPI, PostgreSQL, AI runtime, XAI và kết quả hiển thị lại cho học sinh/cố vấn.",
        width,
    )

    actors = [
        ("Người dùng", 170, PALETTE["blue"]),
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
    seq(y, 0, 1, "Nhập hồ sơ / gửi yêu cầu dự đoán", PALETTE["blue"])
    y += 95
    seq(y, 1, 2, "POST /api/v1/predictions", PALETTE["blue"])
    y += 95
    seq(y, 2, 3, "Kiểm tra JWT, role và quyền truy cập", PALETTE["teal"])
    y += 72
    seq(y, 3, 2, "Cho phép hoặc từ chối", PALETTE["teal"])
    y += 92
    seq(y, 2, 4, "Lấy student, survey_response, active model", PALETTE["green"])
    y += 72
    seq(y, 4, 2, "Trả hồ sơ + feature + model_version", PALETTE["green"])
    y += 95
    seq(y, 2, 5, "predict(features)", PALETTE["purple"])

    draw.rounded_rectangle((1640, y + 36, 1885, y + 112), radius=20, fill=PALETTE["purple_soft"], outline=PALETTE["purple"], width=2)
    center_text(draw, (1762, y + 63), "Validate + normalize", font(19, bold=True), PALETTE["purple"])
    center_text(draw, (1762, y + 91), "preprocess + predict_proba", font(18), PALETTE["slate"])
    y += 135
    seq(y, 5, 6, "Sinh local explanation: top feature impact", PALETTE["amber"])
    y += 72
    seq(y, 6, 5, "positive/negative factors", PALETTE["amber"])
    y += 95
    seq(y, 5, 2, "Prediction payload: label, probability, warning, XAI", PALETTE["purple"])
    y += 95
    seq(y, 2, 4, "Lưu prediction_results + xai_explanations", PALETTE["green"])
    y += 78
    seq(y, 2, 1, "JSON result", PALETTE["blue"])
    y += 78
    seq(y, 1, 0, "Hiển thị nhãn, xác suất, XAI, khuyến nghị", PALETTE["blue"])

    card(
        draw,
        (120, 1515, 825, 1705),
        "Cổng kiểm soát",
        "Backend là bộ điều phối trung tâm: xác thực, chuẩn hóa request, gọi AI, lưu kết quả và trả contract ổn định cho frontend.",
        PALETTE["teal"],
        fill=PALETTE["paper"],
        title_size=24,
        body_size=19,
    )
    card(
        draw,
        (905, 1515, 1605, 1705),
        "Cảnh báo độ tin cậy",
        "low_confidence khi confidence < 0.55; ambiguous_top_classes khi chênh lệch top-2 < 0.10.",
        PALETTE["red"],
        fill=PALETTE["red_soft"],
        title_size=24,
        body_size=19,
    )
    card(
        draw,
        (1685, 1515, 2280, 1705),
        "Truy vết",
        "Mỗi kết quả gắn student_id, survey_response_id, model_version, input_snapshot và explanation.",
        PALETTE["green"],
        fill=PALETTE["paper"],
        title_size=24,
        body_size=19,
    )

    save(image, "figure_4_2_online_prediction_workflow.png")


def figure_ai_pipeline() -> None:
    width, height = 2200, 1350
    image, draw = new_canvas(width, height)
    header(
        draw,
        "Pipeline AI Model Layer: HXAIB-XGB và XAI",
        "Pipeline triển khai thực tế trong ai/career_ai: schema, preprocessing, XGBoost, xác suất 4 lớp, cảnh báo độ tin cậy và giải thích yếu tố ảnh hưởng.",
        width,
    )

    steps = [
        ("Input JSON", "45 feature khảo sát/hồ sơ\nstudent_id + feature_set_version", PALETTE["blue"], PALETTE["blue_soft"]),
        ("Chuẩn hóa", "Unicode normalize\nmissing/unknown safe", PALETTE["teal"], PALETTE["teal_soft"]),
        ("Feature schema", "Đúng thứ tự feature_schema.json\nkhông phụ thuộc thứ tự JSON", PALETTE["green"], PALETTE["green_soft"]),
        ("Preprocessing", "SimpleImputer + OrdinalEncoder\nsklearn ColumnTransformer", PALETTE["amber"], PALETTE["amber_soft"]),
        ("Hybrid XGBoost", "XGBClassifier\n120 trees, max_depth=4", PALETTE["purple"], PALETTE["purple_soft"]),
        ("Output contract", "label + probabilities\nconfidence + warning_flags", PALETTE["red"], PALETTE["red_soft"]),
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

    # Artifact band
    shadowed_round_rect(draw, (130, 585, 2070, 760), 28, PALETTE["paper"])
    draw.text((165, 620), "Model artifact đang dùng", font=font(29, bold=True), fill=PALETTE["ink"])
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

    # XAI and metric outputs
    card(
        draw,
        (130, 835, 695, 1112),
        "XAI cục bộ",
        [
            "Tạo top 5 yếu tố làm tăng/kéo giảm dự đoán cho từng học sinh.",
            "Implementation hiện tại: feature_importance_proxy; thiết kế sẵn để thay bằng SHAP.",
        ],
        PALETTE["amber"],
        fill=PALETTE["amber_soft"],
        title_size=28,
        body_size=21,
    )
    card(
        draw,
        (815, 835, 1380, 1112),
        "XAI toàn cục",
        [
            "feature_ranking.csv lưu mutual information ranking.",
            "Top feature: nghề thành công từ hướng nghiệp, kỹ năng nghe/viết, quan tâm kỹ thuật...",
        ],
        PALETTE["teal"],
        fill=PALETTE["teal_soft"],
        title_size=28,
        body_size=21,
    )
    card(
        draw,
        (1500, 835, 2070, 1112),
        "Hiệu năng artifact",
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
        "Các số liệu lấy từ ai/artifacts/xgb_extended_best_v2/manifest.json và metrics.json.",
    )
    save(image, "figure_4_3_ai_xai_pipeline.png")


def table_box(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    title: str,
    rows: list[tuple[str, bool]],
    accent: str,
) -> None:
    shadowed_round_rect(draw, box, 22, PALETTE["paper"])
    x1, y1, x2, y2 = box
    draw.rectangle((x1, y1, x2, y1 + 50), fill=accent)
    center_text(draw, ((x1 + x2) // 2, y1 + 26), title, font(22, bold=True), "#FFFFFF")
    y = y1 + 66
    for row, is_json in rows:
        fill = PALETTE["amber_soft"] if is_json else PALETTE["slate_soft"]
        draw.rounded_rectangle((x1 + 18, y, x2 - 18, y + 35), radius=10, fill=fill)
        draw.text((x1 + 31, y + 7), row, font=font(17, bold=is_json), fill=PALETTE["ink"] if is_json else PALETTE["slate"])
        if is_json:
            draw.text((x2 - 78, y + 7), "JSON", font=font(15, bold=True), fill=PALETTE["amber"])
        y += 43


def relation(draw: ImageDraw.ImageDraw, start: tuple[int, int], end: tuple[int, int], label: str) -> None:
    draw.line((start, end), fill=PALETTE["slate"], width=4)
    mx = (start[0] + end[0]) // 2
    my = (start[1] + end[1]) // 2
    tw, th = text_size(draw, label, font(18, bold=True))
    draw.rounded_rectangle((mx - tw // 2 - 12, my - th // 2 - 8, mx + tw // 2 + 12, my + th // 2 + 8), radius=12, fill=PALETTE["paper"], outline=PALETTE["line"])
    center_text(draw, (mx, my), label, font(18, bold=True), PALETTE["slate"])


def figure_database() -> None:
    width, height = 2200, 1600
    image, draw = new_canvas(width, height)
    header(
        draw,
        "Thiết kế Database: Hybrid Relational - JSONB",
        "Mô hình lưu trữ kết hợp khóa quan hệ cho dữ liệu lõi và JSONB cho dữ liệu khảo sát, xác suất, cấu hình model, log và giải thích XAI.",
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
        "Ý nghĩa thiết kế",
        "Dữ liệu lõi dùng ràng buộc SQL để nhất quán; các payload phân tích thay đổi thường xuyên được lưu JSONB để không cần thêm NoSQL riêng.",
        PALETTE["green"],
        fill=PALETTE["green_soft"],
        title_size=26,
        body_size=21,
    )
    card(
        draw,
        (1215, 1305, 2100, 1488),
        "Triển khai dự án",
        "Docker Compose dùng PostgreSQL 16; backend local mặc định SQLite nhưng schema giữ cùng boundary SQLAlchemy.",
        PALETTE["blue"],
        fill=PALETTE["blue_soft"],
        title_size=25,
        body_size=20,
    )

    save(image, "figure_4_4_database_hybrid_jsonb.png")


def figure_lifecycle() -> None:
    width, height = 2200, 1350
    image, draw = new_canvas(width, height)
    header(
        draw,
        "Vòng đời dữ liệu, mô hình và khả năng truy vết",
        "Luồng batch training tách khỏi request người dùng, đồng thời lưu đầy đủ version để so sánh, tái huấn luyện và kiểm định.",
        width,
    )

    stages = [
        ("Data Store", "Hồ sơ học sinh\nsurvey answers\nraw dataset", PALETTE["blue"], PALETTE["blue_soft"]),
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
    centers = []
    for idx, (title, body, accent, fill) in enumerate(stages):
        x = x0 + idx * (w + gap)
        centers.append((x + w // 2, y + h // 2))
        card(draw, (x, y, x + w, y + h), title, body, accent, fill=fill, title_size=25, body_size=20, radius=24)
        if idx < len(stages) - 1:
            arrow(draw, (x + w + 6, y + h // 2), (x + w + gap - 6, y + h // 2), PALETTE["slate"], width=4)

    # Persistent traces
    card(
        draw,
        (115, 690, 670, 940),
        "Dữ liệu được ghi lại",
        [
            "input_snapshot cho từng request",
            "survey_response_id và student_id",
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
        "Đánh giá model",
        [
            "Accuracy 76.95%",
            "Weighted F1 74.74%",
            "Macro F1 58.89%",
            "Confusion matrix và classification report",
        ],
        PALETTE["purple"],
        fill=PALETTE["paper"],
        title_size=28,
        body_size=21,
    )
    card(
        draw,
        (1530, 690, 2075, 940),
        "Giám sát vận hành",
        [
            "latency_ms, status, error_detail",
            "low confidence rate",
            "label distribution theo thời gian",
            "feature drift cho feature quan trọng",
        ],
        PALETTE["red"],
        fill=PALETTE["paper"],
        title_size=28,
        body_size=21,
    )

    arrow(draw, (1800, 940), (1800, 1075), PALETTE["red"], width=5)
    elbow_arrow(draw, [(1800, 1075), (1020, 1075), (1020, 940)], PALETTE["purple"], width=5)
    center_text(draw, (1405, 1043), "retraining định kỳ hoặc khi có drift", font(22, bold=True), PALETTE["slate"])

    shadowed_round_rect(draw, (190, 1095, 2010, 1235), 28, PALETTE["slate_soft"], shadow=False)
    draw.text((230, 1131), "Quy tắc vận hành", font=font(28, bold=True), fill=PALETTE["ink"])
    draw_wrapped(
        draw,
        (570, 1128),
        "Training không chạy trong request người dùng; model cũ không bị ghi đè, chỉ đăng ký version mới và kích hoạt sau khi kiểm định.",
        font(24),
        PALETTE["slate"],
        1360,
        line_gap=8,
    )

    save(image, "figure_4_5_data_model_lifecycle.png")


def figure_decision_support() -> None:
    width, height = 2200, 1350
    image, draw = new_canvas(width, height)
    header(
        draw,
        "Hệ thống hỗ trợ ra quyết định học tập sớm",
        "Cùng một prediction contract được diễn giải khác nhau cho học sinh, cố vấn hướng nghiệp và quản trị viên nhằm tăng minh bạch và khả năng hành động.",
        width,
    )

    # Central prediction result
    shadowed_round_rect(draw, (770, 330, 1430, 735), 34, PALETTE["paper"])
    draw.text((825, 380), "Prediction Contract", font=font(36, bold=True), fill=PALETTE["ink"])
    result_items = [
        ("predicted_label_vi", "Nhóm ngành dự báo"),
        ("probabilities", "Xác suất theo 4 nhóm"),
        ("confidence", "Độ tin cậy"),
        ("warning_flags", "Cảnh báo cần tư vấn sâu"),
        ("explanation", "Yếu tố ảnh hưởng tích cực/tiêu cực"),
    ]
    y = 448
    for key, desc in result_items:
        pill(draw, (825, y), key, PALETTE["blue_soft"], PALETTE["blue"], size=18)
        draw.text((1075, y + 7), desc, font=font(20), fill=PALETTE["slate"])
        y += 54

    roles = [
        (
            "Học sinh",
            (105, 290, 610, 585),
            PALETTE["blue"],
            PALETTE["blue_soft"],
            ["Xem nhóm ngành đang phù hợp", "Nhìn xác suất và yếu tố ảnh hưởng", "Nhận gợi ý học tập để trao đổi thêm"],
        ),
        (
            "Giáo viên / Cố vấn",
            (105, 710, 610, 1050),
            PALETTE["teal"],
            PALETTE["teal_soft"],
            ["Lọc học sinh confidence thấp", "Xem lịch sử dự đoán và XAI", "Ghi chú bối cảnh tư vấn trước khi kết luận"],
        ),
        (
            "Quản trị viên",
            (1590, 290, 2095, 585),
            PALETTE["purple"],
            PALETTE["purple_soft"],
            ["Quản lý tài khoản và role", "Theo dõi model_versions", "Xem thống kê tổng thể và phân phối nhãn"],
        ),
        (
            "Cơ chế an toàn",
            (1590, 710, 2095, 1050),
            PALETTE["red"],
            PALETTE["red_soft"],
            ["Không kết luận tuyệt đối", "Cảnh báo low confidence / ambiguous", "Giữ người tư vấn trong vòng quyết định"],
        ),
    ]

    for title, box, accent, fill, bullets in roles:
        card(draw, box, title, bullets, accent, fill=fill, title_size=29, body_size=21)

    arrow(draw, (610, 438), (770, 480), PALETTE["blue"], width=5)
    arrow(draw, (610, 880), (770, 610), PALETTE["teal"], width=5)
    arrow(draw, (1590, 438), (1430, 480), PALETTE["purple"], width=5)
    arrow(draw, (1590, 880), (1430, 610), PALETTE["red"], width=5)

    shadowed_round_rect(draw, (760, 830, 1440, 1075), 30, PALETTE["green_soft"], outline=PALETTE["green"])
    center_text(draw, (1100, 885), "Quyết định tư vấn cuối cùng", font(32, bold=True), PALETTE["ink"])
    draw_wrapped(
        draw,
        (830, 935),
        "Cố vấn đối chiếu dự đoán, bằng chứng XAI, nguyện vọng học sinh, bối cảnh gia đình và năng lực học tập trước khi đưa ra khuyến nghị.",
        font(24),
        PALETTE["slate"],
        550,
        line_gap=8,
    )
    arrow(draw, (1100, 735), (1100, 830), PALETTE["green"], width=5)

    card(
        draw,
        (270, 1155, 1930, 1255),
        "Thông điệp triển khai",
        "Hệ thống chuyển quá trình định hướng từ cảm tính sang dựa trên dữ liệu, nhưng vẫn giữ vai trò quyết định của con người trong môi trường giáo dục.",
        PALETTE["green"],
        fill=PALETTE["paper"],
        title_size=25,
        body_size=20,
    )

    save(image, "figure_4_6_decision_support_roles.png")


def captions() -> None:
    content = """# Gợi ý chèn hình cho Chương 4

| File | Vị trí đề xuất | Caption đề xuất |
| --- | --- | --- |
| `figure_4_1_system_architecture_5_layers.png` | Sau đoạn mô tả 5 lớp trong mục 4.1 | Hình 4.1. Kiến trúc 5 lớp của hệ thống dự báo định hướng ngành nghề có khả năng giải thích. |
| `figure_4_2_online_prediction_workflow.png` | Trong mục 4.2 System Workflow | Hình 4.2. Sơ đồ tuần tự luồng dự đoán trực tuyến từ frontend đến backend, database, AI runtime và XAI. |
| `figure_4_3_ai_xai_pipeline.png` | Sau phần mô tả AI Model Layer trong mục 4.1 hoặc đầu mục 4.2 | Hình 4.3. Pipeline HXAIB-XGB cho suy luận xác suất và sinh bằng chứng giải thích. |
| `figure_4_4_database_hybrid_jsonb.png` | Trong mục 4.3 System Database | Hình 4.4. Thiết kế cơ sở dữ liệu Hybrid Relational-JSONB cho dữ liệu lõi và dữ liệu phân tích AI/XAI. |
| `figure_4_5_data_model_lifecycle.png` | Cuối mục 4.3 hoặc sau đoạn nói về tái huấn luyện/truy vết | Hình 4.5. Vòng đời dữ liệu, mô hình và khả năng truy vết trong hệ thống. |
| `figure_4_6_decision_support_roles.png` | Cuối mục 4.1 để nhấn mạnh hệ thống hỗ trợ, không thay thế cố vấn | Hình 4.6. Cách các nhóm người dùng khai thác kết quả dự đoán và giải thích để hỗ trợ ra quyết định học tập sớm. |
"""
    (OUT_DIR / "figure_captions.md").write_text(content, encoding="utf-8")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    figure_architecture()
    figure_workflow()
    figure_ai_pipeline()
    figure_database()
    figure_lifecycle()
    figure_decision_support()
    captions()


if __name__ == "__main__":
    main()
