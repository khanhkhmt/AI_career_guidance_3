import {
  AlertTriangle,
  BarChart3,
  ClipboardList,
  Database,
  Gauge,
  GraduationCap,
  History,
  Layers3,
  Settings2,
  ShieldCheck,
  UsersRound,
} from "lucide-react";
import type { ReactNode } from "react";
import type { AdminStatistics, ChartDatum, ModelVersion } from "../../api/admin.api";
import type { Student } from "../../api/students.api";
import type { SurveyTemplate } from "../../types/survey";

type AdminView = "overview" | "users" | "survey" | "careers" | "models" | "logs";

interface AdminDashboardProps {
  activeView: AdminView;
  stats: AdminStatistics | null;
  students: Student[];
  modelVersions: ModelVersion[];
  template: SurveyTemplate | null;
}

const FALLBACK_STATS: AdminStatistics = {
  total_students: 0,
  total_predictions: 0,
  average_confidence: 0,
  low_confidence_count: 0,
  warning_count: 0,
  label_distribution: [],
  confidence_buckets: [],
  warning_distribution: [],
};

const CAREER_GROUPS = [
  { code: "engineering_technology", name: "Kĩ thuật, công nghệ", status: "Mô hình thử nghiệm hỗ trợ" },
  { code: "social", name: "Xã hội", status: "Mô hình thử nghiệm hỗ trợ" },
  { code: "management", name: "Quản lý", status: "Mô hình thử nghiệm hỗ trợ" },
  { code: "clerical_office", name: "Nghiệp vụ", status: "Mô hình thử nghiệm hỗ trợ" },
  { code: "art_creative", name: "Nghệ thuật", status: "Danh mục mở rộng" },
  { code: "research_science", name: "Nghiên cứu", status: "Danh mục mở rộng" },
];

const DEMO_USERS = [
  { email: "student@example.com", name: "Học sinh mẫu", role: "Học sinh", status: "Đang hoạt động" },
  { email: "counselor@example.com", name: "Cố vấn mẫu", role: "Cố vấn", status: "Đang hoạt động" },
  { email: "admin@example.com", name: "Quản trị mẫu", role: "Quản trị viên", status: "Đang hoạt động" },
];

export function AdminDashboard({ activeView, stats, students, modelVersions, template }: AdminDashboardProps) {
  const data = stats ?? FALLBACK_STATS;

  if (activeView === "users") {
    return <UsersPanel students={students} />;
  }

  if (activeView === "survey") {
    return <SurveyPanel template={template} />;
  }

  if (activeView === "careers") {
    return <CareerPanel />;
  }

  if (activeView === "models") {
    return <ModelPanel modelVersions={modelVersions} />;
  }

  if (activeView === "logs") {
    return <LogsPanel stats={data} modelVersions={modelVersions} />;
  }

  return <OverviewPanel stats={data} students={students} modelVersions={modelVersions} />;
}

function OverviewPanel({
  stats,
  students,
  modelVersions,
}: {
  stats: AdminStatistics;
  students: Student[];
  modelVersions: ModelVersion[];
}) {
  const labelDistribution = withEmptyState(stats.label_distribution);
  const confidenceBuckets = withEmptyState(stats.confidence_buckets);
  const warningDistribution = withEmptyState(stats.warning_distribution);
  const activeModel = modelVersions.find((model) => model.is_active);

  return (
    <div className="admin-dashboard friendly-dashboard">
      <section className="admin-hero friendly-hero">
        <div>
          <div className="eyebrow">Bảng điều khiển quản trị</div>
          <h2>Tổng quan vận hành tư vấn hướng nghiệp</h2>
          <p>
            Theo dõi dữ liệu học sinh, kết quả dự đoán, cảnh báo cần tư vấn thêm và trạng thái model đang phục vụ hệ thống.
          </p>
        </div>
        <div className="admin-status">
          <Gauge size={22} />
          <span>{activeModel ? activeModel.version : "Chưa có mô hình đang hoạt động"}</span>
        </div>
      </section>

      <section className="admin-kpis">
        <MetricCard icon={<UsersRound size={20} />} label="Học sinh" value={String(stats.total_students)} />
        <MetricCard icon={<ClipboardList size={20} />} label="Lượt dự đoán" value={String(stats.total_predictions)} />
        <MetricCard icon={<Gauge size={20} />} label="Độ tin cậy TB" value={formatPercent(stats.average_confidence)} />
        <MetricCard icon={<AlertTriangle size={20} />} label="Cần xem lại" value={String(stats.warning_count)} />
      </section>

      <div className="dashboard-charts">
        <section className="panel chart-panel">
          <div className="panel-heading">
            <h3>Phân bố nhóm ngành dự đoán</h3>
            <span>{stats.total_predictions} lượt</span>
          </div>
          <BarChart data={labelDistribution} />
        </section>

        <section className="panel chart-panel">
          <div className="panel-heading">
            <h3>Mức độ tin cậy</h3>
            <span>{formatPercent(stats.average_confidence)} trung bình</span>
          </div>
          <DonutChart data={confidenceBuckets} />
        </section>

        <section className="panel chart-panel">
          <div className="panel-heading">
            <h3>Cần can thiệp tư vấn</h3>
            <span>{stats.low_confidence_count} kết quả thấp</span>
          </div>
          <HorizontalChart data={warningDistribution} />
        </section>
      </div>

      <section className="panel admin-panel-wide">
        <div className="panel-heading">
          <h3>Hồ sơ học sinh gần đây</h3>
          <span>{students.length} hồ sơ</span>
        </div>
        <StudentTable students={students} />
      </section>
    </div>
  );
}

function UsersPanel({ students }: { students: Student[] }) {
  return (
    <div className="admin-grid">
      <section className="panel admin-panel-wide">
        <div className="panel-heading">
          <div>
            <div className="eyebrow">Người dùng và vai trò</div>
            <h3>Tài khoản mẫu và phân quyền</h3>
          </div>
          <span>Phân quyền: học sinh / cố vấn / quản trị viên</span>
        </div>
        <div className="admin-table">
          <div className="admin-table-head user-head">
            <span>Email</span>
            <span>Họ tên</span>
            <span>Vai trò</span>
            <span>Trạng thái</span>
          </div>
          {DEMO_USERS.map((user) => (
            <div className="admin-table-row user-head" key={user.email}>
              <strong>{user.email}</strong>
              <span>{user.name}</span>
              <span className="status-pill">{user.role}</span>
              <span className="status-pill active">{user.status}</span>
            </div>
          ))}
        </div>
      </section>

      <section className="panel">
        <h3>Quy tắc truy cập</h3>
        <div className="admin-actions-list">
          <ActionItem icon={<ShieldCheck size={18} />} title="Học sinh" text="Chỉ xem hồ sơ và kết quả của chính mình." />
          <ActionItem icon={<UsersRound size={18} />} title="Cố vấn" text="Xem danh sách học sinh được phân quyền và lịch sử dự đoán." />
          <ActionItem icon={<Settings2 size={18} />} title="Quản trị viên" text="Quản trị danh mục, mẫu khảo sát, mô hình và nhật ký vận hành." />
        </div>
      </section>

      <section className="panel admin-panel-wide">
        <div className="panel-heading">
          <h3>Hồ sơ học sinh trong hệ thống</h3>
          <span>{students.length} hồ sơ</span>
        </div>
        <StudentTable students={students} />
      </section>
    </div>
  );
}

function SurveyPanel({ template }: { template: SurveyTemplate | null }) {
  if (!template) {
    return <section className="panel empty-state">Chưa nạp được mẫu khảo sát đang hoạt động.</section>;
  }

  const totalFields = template.sections.reduce((sum, section) => sum + section.fields.length, 0);

  return (
    <div className="admin-dashboard">
      <section className="admin-hero">
        <div>
          <div className="eyebrow">Mẫu khảo sát</div>
          <h2>{template.template_id}</h2>
          <p>
            Mẫu được dựng theo lược đồ từ máy chủ, dùng bộ đặc trưng {template.feature_set_version} cho mô hình {template.model_version}.
          </p>
        </div>
        <div className="admin-status">
          <ClipboardList size={22} />
          <span>{totalFields} câu hỏi</span>
        </div>
      </section>

      <div className="template-section-grid">
        {template.sections.map((section) => (
          <section className="panel" key={section.title}>
            <div className="panel-heading">
              <h3>{section.title}</h3>
              <span>{section.fields.length} trường</span>
            </div>
            <ul className="field-audit-list">
              {section.fields.slice(0, 8).map((field) => (
                <li key={field.name}>
                  <strong>{field.label}</strong>
                  <span>{field.type}</span>
                </li>
              ))}
            </ul>
            {section.fields.length > 8 && <div className="muted">Còn {section.fields.length - 8} trường khác trong phần này.</div>}
          </section>
        ))}
      </div>
    </div>
  );
}

function CareerPanel() {
  return (
    <section className="panel">
      <div className="panel-heading">
        <div>
          <div className="eyebrow">Danh mục nhóm ngành</div>
          <h3>6 nhóm ngành nền của hệ thống</h3>
        </div>
        <span>4 nhóm mô hình thử nghiệm hỗ trợ, 2 nhóm giữ cho mở rộng</span>
      </div>
      <div className="career-grid">
        {CAREER_GROUPS.map((group) => (
          <article className="career-card" key={group.code}>
            <GraduationCap size={22} />
            <h4>{group.name}</h4>
            <code>{group.code}</code>
            <span className={group.status.includes("hỗ trợ") ? "status-pill active" : "status-pill"}>{group.status}</span>
          </article>
        ))}
      </div>
    </section>
  );
}

function ModelPanel({ modelVersions }: { modelVersions: ModelVersion[] }) {
  return (
    <div className="admin-grid">
      <section className="panel admin-panel-wide">
        <div className="panel-heading">
          <div>
            <div className="eyebrow">Kho phiên bản mô hình</div>
            <h3>Phiên bản mô hình</h3>
          </div>
          <span>{modelVersions.length} phiên bản</span>
        </div>
        <div className="model-version-list">
          {modelVersions.length === 0 && <div className="empty-state">Chưa có phiên bản mô hình nào trong cơ sở dữ liệu.</div>}
          {modelVersions.map((model) => (
            <article className="model-version-card" key={model.id}>
              <div>
                <h4>{model.version}</h4>
                <span>{model.feature_set_version}</span>
              </div>
              <span className={model.is_active ? "status-pill active" : "status-pill"}>{model.is_active ? "Đang hoạt động" : "Tạm dừng"}</span>
              <dl>
                <dt>Tệp mô hình</dt>
                <dd>{model.artifact_uri}</dd>
                <dt>Độ chính xác</dt>
                <dd>{formatMetric(model.metrics.accuracy)}</dd>
                <dt>F1 có trọng số</dt>
                <dd>{formatMetric(model.metrics.weighted_f1)}</dd>
                <dt>F1 trung bình</dt>
                <dd>{formatMetric(model.metrics.macro_f1)}</dd>
              </dl>
            </article>
          ))}
        </div>
      </section>

      <section className="panel">
        <h3>Checklist vận hành</h3>
        <div className="admin-actions-list">
          <ActionItem icon={<Database size={18} />} title="Tệp mô hình" text="Quy trình, bản mô tả và lược đồ đặc trưng phải cùng phiên bản." />
          <ActionItem icon={<Layers3 size={18} />} title="Bộ đặc trưng" text="Máy chủ kiểm tra đúng notebook_top_45_v1 trước khi dự đoán." />
          <ActionItem icon={<BarChart3 size={18} />} title="Giải thích AI" text="Kết quả cần có phần giải thích cục bộ để truy vết." />
        </div>
      </section>
    </div>
  );
}

function LogsPanel({ stats, modelVersions }: { stats: AdminStatistics; modelVersions: ModelVersion[] }) {
  const activeModel = modelVersions.find((model) => model.is_active);
  const rows = [
    { time: "Hiện tại", event: "Dự đoán", value: `${stats.total_predictions} lượt dự đoán đã lưu` },
    { time: "Hiện tại", event: "Cảnh báo", value: `${stats.warning_count} kết quả cần xem lại` },
    { time: "Khởi động", event: "Mô hình đang dùng", value: activeModel?.version ?? "Chưa xác định" },
    { time: "Khởi động", event: "Bộ đặc trưng", value: activeModel?.feature_set_version ?? "Chưa xác định" },
  ];

  return (
    <section className="panel">
      <div className="panel-heading">
        <div>
          <div className="eyebrow">Nhật ký dự đoán</div>
          <h3>Nhật ký vận hành rút gọn</h3>
        </div>
        <span>Phục vụ giám sát bản thử nghiệm</span>
      </div>
      <div className="admin-table">
        <div className="admin-table-head log-head">
          <span>Thời điểm</span>
          <span>Sự kiện</span>
          <span>Giá trị</span>
        </div>
        {rows.map((row) => (
          <div className="admin-table-row log-head" key={`${row.time}-${row.event}`}>
            <span>{row.time}</span>
            <strong>{row.event}</strong>
            <span>{row.value}</span>
          </div>
        ))}
      </div>
    </section>
  );
}

function StudentTable({ students }: { students: Student[] }) {
  return (
    <div className="admin-table">
      <div className="admin-table-head student-head">
        <span>Mã HS</span>
        <span>Họ tên</span>
        <span>Trường</span>
        <span>Lớp</span>
      </div>
      {students.length === 0 && <div className="empty-state">Chưa có hồ sơ học sinh.</div>}
      {students.map((student) => (
        <div className="admin-table-row student-head" key={student.id}>
          <span>{student.student_code ?? "-"}</span>
          <strong>{student.full_name}</strong>
          <span>{student.school_name ?? "-"}</span>
          <span>{student.class_name ?? "-"}</span>
        </div>
      ))}
    </div>
  );
}

function MetricCard({ icon, label, value }: { icon: ReactNode; label: string; value: string }) {
  return (
    <div className="metric-card friendly-metric">
      <div>{icon}</div>
      <span>{label}</span>
      <strong>{value}</strong>
    </div>
  );
}

function ActionItem({ icon, title, text }: { icon: ReactNode; title: string; text: string }) {
  return (
    <div className="action-item">
      <div>{icon}</div>
      <strong>{title}</strong>
      <span>{text}</span>
    </div>
  );
}

function BarChart({ data }: { data: ChartDatum[] }) {
  const max = Math.max(...data.map((item) => item.count), 1);
  return (
    <div className="bar-chart">
      {data.map((item) => (
        <div className="bar-item" key={item.label}>
          <div className="bar-label">
            <span>{item.label}</span>
            <strong>{item.count}</strong>
          </div>
          <div className="chart-track">
            <div className="chart-fill" style={{ width: `${Math.max((item.count / max) * 100, item.count > 0 ? 8 : 0)}%` }} />
          </div>
        </div>
      ))}
    </div>
  );
}

function HorizontalChart({ data }: { data: ChartDatum[] }) {
  const total = Math.max(data.reduce((sum, item) => sum + item.count, 0), 1);
  return (
    <div className="horizontal-chart">
      {data.map((item) => (
        <div className="horizontal-row" key={item.label}>
          <span>{item.label}</span>
          <div className="chart-track">
            <div className="chart-fill alt" style={{ width: `${(item.count / total) * 100}%` }} />
          </div>
          <strong>{item.count}</strong>
        </div>
      ))}
    </div>
  );
}

function DonutChart({ data }: { data: ChartDatum[] }) {
  const total = data.reduce((sum, item) => sum + item.count, 0);
  const high = data.find((item) => item.label === "Cao")?.count ?? 0;
  const medium = data.find((item) => item.label === "Trung binh")?.count ?? 0;
  const highPct = total ? (high / total) * 100 : 0;
  const mediumPct = total ? (medium / total) * 100 : 0;
  const background = `conic-gradient(#0f766e 0 ${highPct}%, #3b82f6 ${highPct}% ${highPct + mediumPct}%, #f59e0b ${highPct + mediumPct}% 100%)`;

  return (
    <div className="donut-layout">
      <div className="donut" style={{ background }}>
        <div>
          <strong>{total}</strong>
          <span>dự đoán</span>
        </div>
      </div>
      <div className="donut-legend">
        {data.map((item, index) => (
          <div key={item.label}>
            <i className={`legend-dot legend-${index}`} />
            <span>{item.label}</span>
            <strong>{item.count}</strong>
          </div>
        ))}
      </div>
    </div>
  );
}

function withEmptyState(data: ChartDatum[]): ChartDatum[] {
  if (data.length > 0) {
    return data;
  }
  return [{ label: "Chưa có dữ liệu", count: 0 }];
}

function formatPercent(value: number): string {
  if (!Number.isFinite(value) || value <= 0) {
    return "-";
  }
  return `${(value * 100).toFixed(1)}%`;
}

function formatMetric(value: unknown): string {
  return typeof value === "number" ? value.toFixed(4) : "-";
}
