# 04. Hướng Dẫn Code Frontend

Frontend cần là giao diện làm việc thực tế cho học sinh, giáo viên/cố vấn và quản trị viên. Không làm landing page marketing cho MVP; màn hình đầu tiên sau đăng nhập phải dẫn vào thao tác chính.

## 1. Stack đề xuất

- React + TypeScript.
- Vite cho MVP nhanh, hoặc Next.js nếu muốn routing/file-based và SSR sau này.
- React Hook Form + Zod cho form khảo sát.
- TanStack Query cho API state.
- Recharts/ECharts cho biểu đồ xác suất và feature impact.
- Tailwind hoặc CSS modules, tùy team.

## 2. Cấu trúc thư mục

```text
frontend/
  src/
    app/
      App.tsx
      router.tsx
      providers.tsx
    api/
      client.ts
      auth.api.ts
      students.api.ts
      survey.api.ts
      predictions.api.ts
    components/
      layout/
      ui/
      charts/
      forms/
    features/
      auth/
      student-profile/
      survey/
      prediction-result/
      counselor-dashboard/
      admin/
    routes/
    stores/
    types/
      api.ts
      survey.ts
      prediction.ts
    tests/
```

## 3. Luồng màn hình theo vai trò

### 3.1 Học sinh

1. Đăng nhập.
2. Xem/cập nhật hồ sơ cá nhân.
3. Điền khảo sát định hướng.
4. Gửi dự đoán.
5. Xem kết quả:
   - Nhóm ngành dự đoán.
   - Confidence.
   - Top xác suất theo nhóm ngành.
   - Yếu tố ảnh hưởng chính.
   - Cảnh báo khi cần tư vấn thêm.
   - Gợi ý học tập/kỹ năng nếu có.

### 3.2 Giáo viên/Cố vấn

1. Dashboard danh sách học sinh.
2. Bộ lọc theo lớp, nhóm ngành dự đoán, confidence thấp, thời điểm dự đoán.
3. Trang chi tiết học sinh.
4. Xem lịch sử dự đoán và XAI.
5. Ghi chú tư vấn.

### 3.3 Quản trị viên

1. Quản lý user/role.
2. Quản lý survey template.
3. Quản lý danh mục nhóm ngành.
4. Xem model version đang active.
5. Xem metric model, training run và inference log.

## 4. Component chính

| Component | Trách nhiệm |
| --- | --- |
| `SurveyWizard` | Render form khảo sát theo schema backend. |
| `SurveyFieldRenderer` | Render input theo loại field: select, radio, scale, checkbox. |
| `PredictionSummary` | Hiển thị nhãn, confidence và warning. |
| `ProbabilityChart` | Biểu đồ xác suất từng nhóm ngành. |
| `FeatureImpactList` | Danh sách feature ảnh hưởng tích cực/tiêu cực. |
| `ConfidenceBadge` | Trạng thái độ tin cậy: cao, trung bình, thấp. |
| `StudentPredictionHistory` | Lịch sử dự đoán. |
| `CounselorStudentTable` | Bảng học sinh cho cố vấn. |
| `ModelVersionPanel` | Thông tin model active cho admin. |

## 5. Survey form schema-driven

Frontend không hard-code toàn bộ 54 câu hỏi trong component. Backend trả schema:

```json
{
  "template_id": "career_survey_v1",
  "feature_set_version": "fs_xgb_54_v1",
  "sections": [
    {
      "title": "Thông tin học tập",
      "fields": [
        {
          "name": "Q5P1_cat_gender",
          "label": "Giới tính",
          "type": "single_select",
          "required": true,
          "options": ["Nam", "Nữ"]
        }
      ]
    }
  ]
}
```

Frontend render theo `type`:

- `single_select`
- `radio`
- `scale_1_5`
- `likert`
- `multi_select`
- `text`

## 6. Trang kết quả dự đoán

Nội dung bắt buộc:

- Nhãn dự đoán và mô tả ngắn.
- Xác suất top-k.
- Biểu đồ xác suất tất cả nhóm ngành model hỗ trợ.
- Cảnh báo:
  - Confidence thấp.
  - Top-2 xác suất gần nhau.
  - Model hiện chưa hỗ trợ đủ 6 nhóm nếu dùng baseline 4 lớp.
- Feature impact:
  - "Yếu tố làm mô hình nghiêng về nhóm này".
  - "Yếu tố làm mô hình giảm khả năng nhóm này".
- Nút cho cố vấn/học sinh xem lịch sử.

Không hiển thị kết quả như phán quyết tuyệt đối. Copywriting nên dùng:

- "Mô hình đang nghiêng về..."
- "Các yếu tố nổi bật trong hồ sơ này..."
- "Nên trao đổi thêm với cố vấn nếu kết quả chưa rõ ràng."

## 7. API client

Tạo một client chung:

```ts
export async function apiRequest<T>(
  path: string,
  options: RequestInit = {},
): Promise<T> {
  const response = await fetch(`${import.meta.env.VITE_API_URL}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${getAccessToken()}`,
      ...options.headers,
    },
  });

  if (!response.ok) {
    throw await response.json();
  }

  return response.json() as Promise<T>;
}
```

## 8. TypeScript types tối thiểu

```ts
export type CareerLabel =
  | "engineering_technology"
  | "social"
  | "management"
  | "clerical_office"
  | "art_creative"
  | "research_science";

export interface PredictionProbability {
  label: CareerLabel;
  label_vi: string;
  probability: number;
}

export interface FeatureImpact {
  feature: string;
  display_name: string;
  value: unknown;
  impact: number;
}

export interface PredictionResult {
  prediction_id: string;
  student_id: string;
  model_version: string;
  feature_set_version: string;
  predicted_label: CareerLabel;
  predicted_label_vi: string;
  confidence: number;
  probabilities: PredictionProbability[];
  warning_flags: string[];
  explanation: {
    positive: FeatureImpact[];
    negative: FeatureImpact[];
  };
  created_at: string;
}
```

## 9. UX rules

- Form dài phải chia section, có progress rõ.
- Không làm người dùng mất dữ liệu khi refresh hoặc chuyển bước; lưu draft local hoặc backend.
- Mọi lỗi validation phải chỉ rõ field.
- Bảng dashboard cần filter/sort, không chỉ liệt kê tĩnh.
- Biểu đồ xác suất phải có số phần trăm, không chỉ màu.
- Feature impact phải dùng tên dễ hiểu, không chỉ code `Q7P2O...`.
- Mobile dùng layout một cột; desktop dùng panel kết quả + panel giải thích.

## 10. Test frontend bắt buộc

- Render form từ schema.
- Validate required fields.
- Submit survey thành công.
- Hiển thị prediction result đúng khi API trả success.
- Hiển thị warning khi `warning_flags` không rỗng.
- Student không thấy menu admin/counselor.
- Counselor dashboard filter được confidence thấp.
