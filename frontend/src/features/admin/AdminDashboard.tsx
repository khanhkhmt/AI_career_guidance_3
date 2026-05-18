import {
  AlertTriangle,
  BarChart3,
  ClipboardList,
  Database,
  Gauge,
  GraduationCap,
  Layers3,
  Settings2,
  ShieldCheck,
  UsersRound,
} from "lucide-react";
import type { ReactNode } from "react";
import { useTranslation } from "react-i18next";
import type { TFunction } from "i18next";
import type { AdminStatistics, ChartDatum, ModelVersion } from "../../api/admin.api";
import type { Student } from "../../api/students.api";
import { getCareerLabel } from "../../constants/careerLabels";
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
  { code: "engineering_technology", supported: true },
  { code: "social", supported: true },
  { code: "management", supported: true },
  { code: "clerical_office", supported: true },
  { code: "art_creative", supported: false },
  { code: "research_science", supported: false },
] as const;

const DEMO_USERS = [
  { email: "student@example.com", nameKey: "admin.demoStudentName", roleKey: "roles.student" },
  { email: "counselor@example.com", nameKey: "admin.demoCounselorName", roleKey: "roles.counselor" },
  { email: "admin@example.com", nameKey: "admin.demoAdminName", roleKey: "roles.admin" },
] as const;

const BUCKET_CODES = new Set([
  "high",
  "medium",
  "low",
  "needs_review",
  "stable",
  "safe",
  "monitor",
]);

const LEGACY_BUCKET_LABEL_TO_CODE: Record<string, string> = {
  Cao: "high",
  "Trung binh": "medium",
  Thap: "low",
  "Can xem lai": "needs_review",
  "On dinh": "stable",
  "An toan": "safe",
  "Theo doi": "monitor",
};

function translateChartItem(item: ChartDatum, t: TFunction): string {
  const code = item.bucket ?? LEGACY_BUCKET_LABEL_TO_CODE[item.label];
  if (code && BUCKET_CODES.has(code)) {
    const translated = t(`admin.bucket.${code}`);
    if (translated && translated !== `admin.bucket.${code}`) {
      return translated;
    }
  }
  return getCareerLabel(item.label, t, item.label);
}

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
  const { t } = useTranslation();
  const labelDistribution = withEmptyState(stats.label_distribution, t);
  const confidenceBuckets = withEmptyState(stats.confidence_buckets, t);
  const warningDistribution = withEmptyState(stats.warning_distribution, t);
  const activeModel = modelVersions.find((model) => model.is_active);

  return (
    <div className="admin-dashboard friendly-dashboard">
      <section className="admin-hero friendly-hero">
        <div>
          <div className="eyebrow">{t("admin.eyebrow")}</div>
          <h2>{t("admin.overviewTitle")}</h2>
          <p>{t("admin.overviewDescription")}</p>
        </div>
        <div className="admin-status">
          <Gauge size={22} />
          <span>{activeModel ? activeModel.version : t("admin.noActiveModel")}</span>
        </div>
      </section>

      <section className="admin-kpis">
        <MetricCard icon={<UsersRound size={20} />} label={t("admin.kpiStudents")} value={String(stats.total_students)} />
        <MetricCard icon={<ClipboardList size={20} />} label={t("admin.kpiPredictions")} value={String(stats.total_predictions)} />
        <MetricCard icon={<Gauge size={20} />} label={t("admin.kpiAverageConfidence")} value={formatPercent(stats.average_confidence)} />
        <MetricCard icon={<AlertTriangle size={20} />} label={t("admin.kpiNeedsReview")} value={String(stats.warning_count)} />
      </section>

      <div className="dashboard-charts">
        <section className="panel chart-panel">
          <div className="panel-heading">
            <h3>{t("admin.distributionTitle")}</h3>
            <span>{t("admin.predictionsCount", { count: stats.total_predictions })}</span>
          </div>
          <BarChart data={labelDistribution} />
        </section>

        <section className="panel chart-panel">
          <div className="panel-heading">
            <h3>{t("admin.confidenceTitle")}</h3>
            <span>{t("admin.averageWithValue", { value: formatPercent(stats.average_confidence) })}</span>
          </div>
          <DonutChart data={confidenceBuckets} />
        </section>

        <section className="panel chart-panel">
          <div className="panel-heading">
            <h3>{t("admin.interventionTitle")}</h3>
            <span>{t("admin.lowResultsCount", { count: stats.low_confidence_count })}</span>
          </div>
          <HorizontalChart data={warningDistribution} />
        </section>
      </div>

      <section className="panel admin-panel-wide">
        <div className="panel-heading">
          <h3>{t("admin.recentStudentsTitle")}</h3>
          <span>{t("admin.profilesCount", { count: students.length })}</span>
        </div>
        <StudentTable students={students} />
      </section>
    </div>
  );
}

function UsersPanel({ students }: { students: Student[] }) {
  const { t } = useTranslation();
  return (
    <div className="admin-grid">
      <section className="panel admin-panel-wide">
        <div className="panel-heading">
          <div>
            <div className="eyebrow">{t("admin.usersEyebrow")}</div>
            <h3>{t("admin.usersTitle")}</h3>
          </div>
          <span>{t("admin.usersRolesSummary")}</span>
        </div>
        <div className="admin-table">
          <div className="admin-table-head user-head">
            <span>{t("admin.colEmail")}</span>
            <span>{t("admin.colName")}</span>
            <span>{t("admin.colRole")}</span>
            <span>{t("admin.colStatus")}</span>
          </div>
          {DEMO_USERS.map((user) => (
            <div className="admin-table-row user-head" key={user.email}>
              <strong>{user.email}</strong>
              <span>{t(user.nameKey)}</span>
              <span className="status-pill">{t(user.roleKey)}</span>
              <span className="status-pill active">{t("admin.statusActive")}</span>
            </div>
          ))}
        </div>
      </section>

      <section className="panel">
        <h3>{t("admin.accessRulesTitle")}</h3>
        <div className="admin-actions-list">
          <ActionItem icon={<ShieldCheck size={18} />} title={t("roles.student")} text={t("admin.accessStudent")} />
          <ActionItem icon={<UsersRound size={18} />} title={t("roles.counselor")} text={t("admin.accessCounselor")} />
          <ActionItem icon={<Settings2 size={18} />} title={t("roles.admin")} text={t("admin.accessAdmin")} />
        </div>
      </section>

      <section className="panel admin-panel-wide">
        <div className="panel-heading">
          <h3>{t("admin.allStudentsTitle")}</h3>
          <span>{t("admin.profilesCount", { count: students.length })}</span>
        </div>
        <StudentTable students={students} />
      </section>
    </div>
  );
}

function SurveyPanel({ template }: { template: SurveyTemplate | null }) {
  const { t } = useTranslation();
  if (!template) {
    return <section className="panel empty-state">{t("admin.surveyEmpty")}</section>;
  }

  const totalFields = template.sections.reduce((sum, section) => sum + section.fields.length, 0);

  return (
    <div className="admin-dashboard">
      <section className="admin-hero">
        <div>
          <div className="eyebrow">{t("admin.surveyEyebrow")}</div>
          <h2>{template.template_id}</h2>
          <p>
            {t("admin.surveyDescription", {
              featureSet: template.feature_set_version,
              model: template.model_version,
            })}
          </p>
        </div>
        <div className="admin-status">
          <ClipboardList size={22} />
          <span>{t("admin.surveyFieldsTotal", { count: totalFields })}</span>
        </div>
      </section>

      <div className="template-section-grid">
        {template.sections.map((section) => (
          <section className="panel" key={section.title}>
            <div className="panel-heading">
              <h3>{section.title}</h3>
              <span>{t("admin.sectionFieldsCount", { count: section.fields.length })}</span>
            </div>
            <ul className="field-audit-list">
              {section.fields.slice(0, 8).map((field) => (
                <li key={field.name}>
                  <strong>{field.label}</strong>
                  <span>{field.type}</span>
                </li>
              ))}
            </ul>
            {section.fields.length > 8 && (
              <div className="muted">
                {t("admin.surveyMoreFields", { count: section.fields.length - 8 })}
              </div>
            )}
          </section>
        ))}
      </div>
    </div>
  );
}

function CareerPanel() {
  const { t } = useTranslation();
  return (
    <section className="panel">
      <div className="panel-heading">
        <div>
          <div className="eyebrow">{t("admin.careerEyebrow")}</div>
          <h3>{t("admin.careerTitle")}</h3>
        </div>
        <span>{t("admin.careerSummary")}</span>
      </div>
      <div className="career-grid">
        {CAREER_GROUPS.map((group) => {
          const statusLabel = group.supported ? t("admin.careerSupported") : t("admin.careerExtended");
          return (
            <article className="career-card" key={group.code}>
              <GraduationCap size={22} />
              <h4>{getCareerLabel(group.code, t, group.code)}</h4>
              <code>{group.code}</code>
              <span className={group.supported ? "status-pill active" : "status-pill"}>{statusLabel}</span>
            </article>
          );
        })}
      </div>
    </section>
  );
}

function ModelPanel({ modelVersions }: { modelVersions: ModelVersion[] }) {
  const { t } = useTranslation();
  return (
    <div className="admin-grid">
      <section className="panel admin-panel-wide">
        <div className="panel-heading">
          <div>
            <div className="eyebrow">{t("admin.modelsEyebrow")}</div>
            <h3>{t("admin.modelsTitle")}</h3>
          </div>
          <span>{t("admin.modelsVersionCount", { count: modelVersions.length })}</span>
        </div>
        <div className="model-version-list">
          {modelVersions.length === 0 && <div className="empty-state">{t("admin.modelsEmpty")}</div>}
          {modelVersions.map((model) => (
            <article className="model-version-card" key={model.id}>
              <div>
                <h4>{model.version}</h4>
                <span>{model.feature_set_version}</span>
              </div>
              <span className={model.is_active ? "status-pill active" : "status-pill"}>
                {model.is_active ? t("admin.statusActive") : t("admin.statusPaused")}
              </span>
              <dl>
                <dt>{t("admin.modelArtifact")}</dt>
                <dd>{model.artifact_uri}</dd>
                <dt>{t("admin.modelAccuracy")}</dt>
                <dd>{formatMetric(model.metrics.accuracy)}</dd>
                <dt>{t("admin.modelWeightedF1")}</dt>
                <dd>{formatMetric(model.metrics.weighted_f1)}</dd>
                <dt>{t("admin.modelMacroF1")}</dt>
                <dd>{formatMetric(model.metrics.macro_f1)}</dd>
              </dl>
            </article>
          ))}
        </div>
      </section>

      <section className="panel">
        <h3>{t("admin.checklistTitle")}</h3>
        <div className="admin-actions-list">
          <ActionItem icon={<Database size={18} />} title={t("admin.checklistArtifactTitle")} text={t("admin.checklistArtifactText")} />
          <ActionItem icon={<Layers3 size={18} />} title={t("admin.checklistFeatureTitle")} text={t("admin.checklistFeatureText")} />
          <ActionItem icon={<BarChart3 size={18} />} title={t("admin.checklistExplainTitle")} text={t("admin.checklistExplainText")} />
        </div>
      </section>
    </div>
  );
}

function LogsPanel({ stats, modelVersions }: { stats: AdminStatistics; modelVersions: ModelVersion[] }) {
  const { t } = useTranslation();
  const activeModel = modelVersions.find((model) => model.is_active);
  const rows = [
    { time: t("admin.logsTimeNow"), event: t("admin.logsEventPrediction"), value: t("admin.logsValuePredictions", { count: stats.total_predictions }) },
    { time: t("admin.logsTimeNow"), event: t("admin.logsEventWarning"), value: t("admin.logsValueWarnings", { count: stats.warning_count }) },
    { time: t("admin.logsTimeBoot"), event: t("admin.logsEventActiveModel"), value: activeModel?.version ?? t("admin.logsUnknown") },
    { time: t("admin.logsTimeBoot"), event: t("admin.logsEventFeatureSet"), value: activeModel?.feature_set_version ?? t("admin.logsUnknown") },
  ];

  return (
    <section className="panel">
      <div className="panel-heading">
        <div>
          <div className="eyebrow">{t("admin.logsEyebrow")}</div>
          <h3>{t("admin.logsTitle")}</h3>
        </div>
        <span>{t("admin.logsSubtitle")}</span>
      </div>
      <div className="admin-table">
        <div className="admin-table-head log-head">
          <span>{t("admin.colTime")}</span>
          <span>{t("admin.colEvent")}</span>
          <span>{t("admin.colValue")}</span>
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
  const { t } = useTranslation();
  return (
    <div className="admin-table">
      <div className="admin-table-head student-head">
        <span>{t("admin.colCode")}</span>
        <span>{t("admin.colName")}</span>
        <span>{t("admin.colSchool")}</span>
        <span>{t("admin.colClass")}</span>
      </div>
      {students.length === 0 && <div className="empty-state">{t("admin.studentsEmpty")}</div>}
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
  const { t } = useTranslation();
  const max = Math.max(...data.map((item) => item.count), 1);
  return (
    <div className="bar-chart">
      {data.map((item) => (
        <div className="bar-item" key={chartItemKey(item)}>
          <div className="bar-label">
            <span>{translateChartItem(item, t)}</span>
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
  const { t } = useTranslation();
  const total = Math.max(data.reduce((sum, item) => sum + item.count, 0), 1);
  return (
    <div className="horizontal-chart">
      {data.map((item) => (
        <div className="horizontal-row" key={chartItemKey(item)}>
          <span>{translateChartItem(item, t)}</span>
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
  const { t } = useTranslation();
  const total = data.reduce((sum, item) => sum + item.count, 0);
  const high = findBucket(data, "high", "Cao");
  const medium = findBucket(data, "medium", "Trung binh");
  const highPct = total ? (high / total) * 100 : 0;
  const mediumPct = total ? (medium / total) * 100 : 0;
  const background = `conic-gradient(#0f766e 0 ${highPct}%, #3b82f6 ${highPct}% ${highPct + mediumPct}%, #f59e0b ${highPct + mediumPct}% 100%)`;

  return (
    <div className="donut-layout">
      <div className="donut" style={{ background }}>
        <div>
          <strong>{total}</strong>
          <span>{t("admin.donutCenter")}</span>
        </div>
      </div>
      <div className="donut-legend">
        {data.map((item, index) => (
          <div key={chartItemKey(item)}>
            <i className={`legend-dot legend-${index}`} />
            <span>{translateChartItem(item, t)}</span>
            <strong>{item.count}</strong>
          </div>
        ))}
      </div>
    </div>
  );
}

function chartItemKey(item: ChartDatum): string {
  return item.bucket ?? item.label;
}

function findBucket(data: ChartDatum[], bucket: string, legacyLabel: string): number {
  const match = data.find((item) => item.bucket === bucket || (!item.bucket && item.label === legacyLabel));
  return match?.count ?? 0;
}

function withEmptyState(data: ChartDatum[], t: TFunction): ChartDatum[] {
  if (data.length > 0) {
    return data;
  }
  return [{ label: t("admin.emptyData"), count: 0 }];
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
