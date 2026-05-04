import { AlertTriangle, BarChart3, ClipboardList, FileText, Search, UsersRound } from "lucide-react";
import { useEffect, useMemo, useState, type ReactNode } from "react";
import type { AdminStatistics } from "../../api/admin.api";
import { listStudentPredictions, type Student } from "../../api/students.api";
import type { PredictionResult } from "../../types/prediction";

type CounselorView = "overview" | "students" | "detail" | "notes";
type ConfidenceFilter = "all" | "low" | "withHistory";

interface CounselorDashboardProps {
  activeView: CounselorView;
  students: Student[];
  stats: AdminStatistics | null;
  onOpenDetail: () => void;
}

export function CounselorDashboard({ activeView, students, stats, onOpenDetail }: CounselorDashboardProps) {
  const [query, setQuery] = useState("");
  const [classFilter, setClassFilter] = useState("all");
  const [confidenceFilter, setConfidenceFilter] = useState<ConfidenceFilter>("all");
  const [selectedStudentId, setSelectedStudentId] = useState<string | null>(students[0]?.id ?? null);
  const [history, setHistory] = useState<PredictionResult[]>([]);
  const [studentHistories, setStudentHistories] = useState<Record<string, PredictionResult[]>>({});
  const [historyLoading, setHistoryLoading] = useState(false);
  const [historyError, setHistoryError] = useState<string | null>(null);
  const [note, setNote] = useState(() => localStorage.getItem("counselor_note") ?? "");

  useEffect(() => {
    if (!selectedStudentId && students[0]) {
      setSelectedStudentId(students[0].id);
    }
  }, [selectedStudentId, students]);

  useEffect(() => {
    if (!selectedStudentId) {
      setHistory([]);
      return;
    }
    setHistoryLoading(true);
    setHistoryError(null);
    void listStudentPredictions(selectedStudentId)
      .then(setHistory)
      .catch((error: unknown) => setHistoryError(error instanceof Error ? error.message : "Không tải được lịch sử dự đoán."))
      .finally(() => setHistoryLoading(false));
  }, [selectedStudentId]);

  useEffect(() => {
    if (students.length === 0) {
      setStudentHistories({});
      return;
    }
    void Promise.all(
      students.map(async (student) => {
        try {
          return [student.id, await listStudentPredictions(student.id)] as const;
        } catch {
          return [student.id, []] as const;
        }
      }),
    ).then((rows) => setStudentHistories(Object.fromEntries(rows)));
  }, [students]);

  const classes = useMemo(() => Array.from(new Set(students.map((student) => student.class_name).filter(Boolean))) as string[], [students]);

  const filteredStudents = useMemo(() => {
    const normalizedQuery = query.trim().toLowerCase();
    return students.filter((student) => {
      const matchesQuery =
        !normalizedQuery ||
        student.full_name.toLowerCase().includes(normalizedQuery) ||
        (student.student_code ?? "").toLowerCase().includes(normalizedQuery) ||
        (student.school_name ?? "").toLowerCase().includes(normalizedQuery);
      const matchesClass = classFilter === "all" || student.class_name === classFilter;
      const studentHistory = studentHistories[student.id] ?? [];
      const latest = studentHistory[0];
      const matchesConfidence =
        confidenceFilter === "all" ||
        (confidenceFilter === "withHistory" && studentHistory.length > 0) ||
        (confidenceFilter === "low" && Boolean(latest && (latest.confidence < 0.55 || latest.warning_flags.length > 0)));
      return matchesQuery && matchesClass && matchesConfidence;
    });
  }, [classFilter, confidenceFilter, query, studentHistories, students]);

  const selectedStudent = students.find((student) => student.id === selectedStudentId) ?? students[0] ?? null;
  const latestPrediction = history[0] ?? null;
  const needsCounseling = stats?.warning_count ?? 0;

  if (activeView === "detail") {
    return (
      <StudentDetail
        student={selectedStudent}
        history={history}
        loading={historyLoading}
        error={historyError}
        onPickStudent={setSelectedStudentId}
        students={students}
      />
    );
  }

  if (activeView === "notes") {
    return (
      <CounselorNotes
        student={selectedStudent}
        note={note}
        latestPrediction={latestPrediction}
        onChange={(value) => {
          setNote(value);
          localStorage.setItem("counselor_note", value);
        }}
      />
    );
  }

  if (activeView === "students") {
    return (
      <StudentsPanel
        students={filteredStudents}
        allStudents={students}
        classes={classes}
        query={query}
        classFilter={classFilter}
        confidenceFilter={confidenceFilter}
        onQuery={setQuery}
        onClassFilter={setClassFilter}
        onConfidenceFilter={setConfidenceFilter}
        onSelect={(studentId) => {
          setSelectedStudentId(studentId);
          onOpenDetail();
        }}
      />
    );
  }

  return (
    <div className="admin-dashboard">
      <section className="admin-hero">
        <div>
          <div className="eyebrow">Không gian cố vấn</div>
          <h2>Bảng điều khiển cố vấn hướng nghiệp</h2>
          <p>Theo dõi học sinh, ưu tiên trường hợp cần tư vấn sâu và xem bằng chứng giải thích khi có dữ liệu dự đoán.</p>
        </div>
        <div className="admin-status">
          <UsersRound size={22} />
          <span>{students.length} học sinh</span>
        </div>
      </section>

      <section className="admin-kpis">
        <MetricCard icon={<UsersRound size={20} />} label="Tổng học sinh" value={String(students.length)} />
        <MetricCard icon={<AlertTriangle size={20} />} label="Cần tư vấn thêm" value={String(needsCounseling)} />
        <MetricCard icon={<ClipboardList size={20} />} label="Lượt dự đoán gần đây" value={stats ? String(stats.total_predictions) : "-"} />
        <MetricCard icon={<BarChart3 size={20} />} label="Độ tin cậy TB" value={stats ? formatPercent(stats.average_confidence) : "-"} />
      </section>

      <div className="counselor-grid">
        <section className="panel">
          <div className="panel-heading">
            <h3>Ưu tiên trong ngày</h3>
            <span>{needsCounseling} cảnh báo</span>
          </div>
          <div className="priority-list">
            <PriorityItem label="Độ tin cậy thấp" value={stats?.low_confidence_count ?? 0} />
            <PriorityItem label="Có cảnh báo" value={stats?.warning_count ?? 0} />
            <PriorityItem label="Chưa có dự đoán" value={Math.max(students.length - (stats?.total_predictions ?? 0), 0)} />
          </div>
        </section>

        <section className="panel">
          <div className="panel-heading">
            <h3>Học sinh đang chọn</h3>
            <span>{selectedStudent?.class_name ?? "-"}</span>
          </div>
          {selectedStudent ? (
            <div className="selected-student">
              <strong>{selectedStudent.full_name}</strong>
              <span>{selectedStudent.student_code ?? "Chưa có mã"} · {selectedStudent.school_name ?? "Chưa có trường"}</span>
              <button type="button" onClick={onOpenDetail}>
                <FileText size={18} />
                Xem chi tiết
              </button>
            </div>
          ) : (
            <div className="empty-state">Chưa có học sinh để theo dõi.</div>
          )}
        </section>
      </div>
    </div>
  );
}

function StudentsPanel({
  students,
  allStudents,
  classes,
  query,
  classFilter,
  confidenceFilter,
  onQuery,
  onClassFilter,
  onConfidenceFilter,
  onSelect,
}: {
  students: Student[];
  allStudents: Student[];
  classes: string[];
  query: string;
  classFilter: string;
  confidenceFilter: ConfidenceFilter;
  onQuery: (value: string) => void;
  onClassFilter: (value: string) => void;
  onConfidenceFilter: (value: ConfidenceFilter) => void;
  onSelect: (studentId: string) => void;
}) {
  return (
    <section className="panel">
      <div className="panel-heading">
        <div>
          <div className="eyebrow">Danh sách học sinh</div>
          <h3>Bộ lọc theo lớp, tên và trạng thái tư vấn</h3>
        </div>
        <span>{students.length}/{allStudents.length} hồ sơ</span>
      </div>

      <div className="filter-bar">
        <label className="search-box">
          <Search size={18} />
          <input value={query} onChange={(event) => onQuery(event.target.value)} placeholder="Tìm theo tên, mã, trường" />
        </label>
        <select value={classFilter} onChange={(event) => onClassFilter(event.target.value)}>
          <option value="all">Tất cả lớp</option>
          {classes.map((className) => (
            <option value={className} key={className}>
              {className}
            </option>
          ))}
        </select>
        <select value={confidenceFilter} onChange={(event) => onConfidenceFilter(event.target.value as ConfidenceFilter)}>
          <option value="all">Tất cả trạng thái</option>
          <option value="low">Cần tư vấn sâu</option>
          <option value="withHistory">Đã có lịch sử</option>
        </select>
      </div>

      <div className="admin-table">
        <div className="admin-table-head counselor-head">
          <span>Mã HS</span>
          <span>Họ tên</span>
          <span>Trường</span>
          <span>Lớp</span>
          <span>Thao tác</span>
        </div>
        {students.length === 0 && <div className="empty-state">Không có học sinh phù hợp bộ lọc hiện tại.</div>}
        {students.map((student) => (
          <div className="admin-table-row counselor-head" key={student.id}>
            <span>{student.student_code ?? "-"}</span>
            <strong>{student.full_name}</strong>
            <span>{student.school_name ?? "-"}</span>
            <span>{student.class_name ?? "-"}</span>
            <button type="button" className="small-button" onClick={() => onSelect(student.id)}>
              Chi tiết
            </button>
          </div>
        ))}
      </div>
    </section>
  );
}

function StudentDetail({
  student,
  history,
  loading,
  error,
  students,
  onPickStudent,
}: {
  student: Student | null;
  history: PredictionResult[];
  loading: boolean;
  error: string | null;
  students: Student[];
  onPickStudent: (studentId: string) => void;
}) {
  if (!student) {
    return <section className="panel empty-state">Chưa có học sinh để xem chi tiết.</section>;
  }

  return (
    <div className="counselor-detail-grid">
      <section className="panel">
        <div className="panel-heading">
          <div>
            <div className="eyebrow">Chi tiết học sinh</div>
            <h3>{student.full_name}</h3>
          </div>
          <select value={student.id} onChange={(event) => onPickStudent(event.target.value)}>
            {students.map((item) => (
              <option value={item.id} key={item.id}>
                {item.full_name}
              </option>
            ))}
          </select>
        </div>
        <dl className="admin-definition">
          <dt>Mã HS</dt>
          <dd>{student.student_code ?? "-"}</dd>
          <dt>Trường</dt>
          <dd>{student.school_name ?? "-"}</dd>
          <dt>Lớp</dt>
          <dd>{student.class_name ?? "-"}</dd>
          <dt>Hồ sơ</dt>
          <dd>{Object.keys(student.profile_data ?? {}).length} thuộc tính</dd>
        </dl>
      </section>

      <section className="panel">
        <div className="panel-heading">
          <h3>Lịch sử dự đoán và XAI</h3>
          <span>{history.length} kết quả</span>
        </div>
        {loading && <div className="empty-state">Đang tải lịch sử dự đoán...</div>}
        {error && <div className="error">{error}</div>}
        {!loading && history.length === 0 && <div className="empty-state">Học sinh này chưa có kết quả dự đoán.</div>}
        <div className="prediction-timeline">
          {history.map((prediction) => (
            <article className="timeline-card" key={prediction.prediction_id}>
              <div>
                <strong>{prediction.predicted_label_vi}</strong>
                <span>{new Date(prediction.created_at).toLocaleString("vi-VN")} · {formatPercent(prediction.confidence)}</span>
              </div>
              {prediction.warning_flags.length > 0 && <span className="status-pill">Cần xem lại</span>}
              <ul>
                {prediction.explanation.positive.slice(0, 3).map((item) => (
                  <li key={item.feature}>{item.display_name}</li>
                ))}
              </ul>
            </article>
          ))}
        </div>
      </section>
    </div>
  );
}

function CounselorNotes({
  student,
  note,
  latestPrediction,
  onChange,
}: {
  student: Student | null;
  note: string;
  latestPrediction: PredictionResult | null;
  onChange: (value: string) => void;
}) {
  return (
    <section className="panel notes-panel">
      <div className="panel-heading">
        <div>
          <div className="eyebrow">Ghi chú tư vấn</div>
          <h3>{student ? `Phiếu trao đổi: ${student.full_name}` : "Phiếu trao đổi"}</h3>
        </div>
        <span>{latestPrediction ? latestPrediction.predicted_label_vi : "Chưa có dự đoán"}</span>
      </div>
      <textarea
        value={note}
        onChange={(event) => onChange(event.target.value)}
        placeholder="Ghi nhận bối cảnh gia đình, lựa chọn đang phân vân, câu hỏi cần trao đổi tiếp..."
      />
      <div className="note-summary">
        <div>
          <strong>Kết quả gần nhất</strong>
          <span>{latestPrediction ? `${latestPrediction.predicted_label_vi} · ${formatPercent(latestPrediction.confidence)}` : "Chưa có dữ liệu"}</span>
        </div>
        <div>
          <strong>Việc cần làm</strong>
          <span>Đối chiếu xác suất top-k, yếu tố ảnh hưởng và nguyện vọng học sinh trước khi kết luận tư vấn.</span>
        </div>
      </div>
    </section>
  );
}

function MetricCard({ icon, label, value }: { icon: ReactNode; label: string; value: string }) {
  return (
    <div className="metric-card">
      <div>{icon}</div>
      <span>{label}</span>
      <strong>{value}</strong>
    </div>
  );
}

function PriorityItem({ label, value }: { label: string; value: number }) {
  return (
    <div className="priority-item">
      <span>{label}</span>
      <strong>{value}</strong>
    </div>
  );
}

function formatPercent(value: number): string {
  if (!Number.isFinite(value) || value <= 0) {
    return "-";
  }
  return `${(value * 100).toFixed(1)}%`;
}
