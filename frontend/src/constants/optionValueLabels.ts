// Reverse map from VI canonical survey option values (as submitted by the
// frontend and stored in PredictionResult.explanation.*.value) to localized
// labels. Backend always stores VI canonical values to keep the
// model_service contract single-language; this map lets the frontend render
// them in the active UI language.
//
// Keys must stay byte-identical with the `value` strings emitted by
// `backend_django/apps/surveys/labels/vi.json`. If you add a new option
// group or rename a value there, add the corresponding entry here too.

const OPTION_VALUE_LABEL_EN: Record<string, string> = {
  // career
  "Kĩ thuật, công nghệ": "Engineering & technology",
  "Xã hội": "Social",
  "Quản lý": "Management",
  "Nghiệp vụ": "Clerical / office work",
  "Nghệ thuật": "Art & creativity",
  "Nghiên cứu": "Research & science",
  // subject
  "Toán": "Mathematics",
  "Ngữ văn": "Vietnamese literature",
  "Vật lý": "Physics",
  "Hóa học": "Chemistry",
  "Sinh học": "Biology",
  "Lịch sử": "History",
  "Địa lý": "Geography",
  "Ngoại ngữ": "Foreign language",
  "Tin học": "Computer Science",
  // yes_no
  "Chưa": "Not yet",
  "Có": "Yes",
  // frequency
  "Chưa bao giờ": "Never",
  "Hiếm khi": "Rarely",
  "Thỉnh thoảng": "Sometimes",
  "Thường xuyên": "Often",
  "Rất thường xuyên": "Very often",
  // agreement
  "Rất thấp": "Very low",
  "Thấp": "Low",
  "Trung bình": "Medium",
  "Cao": "High",
  "Rất cao": "Very high",
  // gender
  Nam: "Male",
  Nữ: "Female",
  Khác: "Other",
};

export function getOptionValueLabel(value: unknown, language: string): string {
  if (value === null || value === undefined) {
    return "";
  }
  if (typeof value !== "string") {
    return String(value);
  }
  if (language === "en") {
    const mapped = OPTION_VALUE_LABEL_EN[value];
    if (mapped) {
      return mapped;
    }
  }
  return value;
}
