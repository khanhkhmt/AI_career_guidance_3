import { AlertTriangle, BarChart3, ClipboardList, FileText, Search, UsersRound } from "lucide-react";
import { useEffect, useMemo, useState, type ReactNode } from "react";
import { useTranslation } from "react-i18next";
import type { AdminStatistics } from "../../api/admin.api";
import { listStudentPredictions, type Student } from "../../api/students.api";
import { getCareerLabel } from "../../constants/careerLabels";
import { getFeatureLabel } from "../../constants/featureLabels";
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
  const { t } = useTranslation();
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
      .catch((error: unknown) =>
        setHistoryError(error instanceof Error ? error.message : t("counselor.historyLoadError")),
      )
      .finally(() => setHistoryLoading(false));
  }, [selectedStudentId, t]);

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
          <div className="eyebrow">{t("counselor.eyebrow")}</div>
          <h2>{t("counselor.title")}</h2>
          <p>{t("counselor.description")}</p>
        </div>
        <div className="admin-status">
          <UsersRound size={22} />
          <span>{t("counselor.studentsCount", { count: students.length })}</span>
        </div>
      </section>

      <section className="admin-kpis">
        <MetricCard icon={<UsersRound size={20} />} label={t("counselor.kpiTotalStudents")} value={String(students.length)} />
        <MetricCard icon={<AlertTriangle size={20} />} label={t("counselor.kpiNeedsCounseling")} value={String(needsCounseling)} />
        <MetricCard icon={<ClipboardList size={20} />} label={t("counselor.kpiRecentPredictions")} value={stats ? String(stats.total_predictions) : "-"} />
        <MetricCard icon={<BarChart3 size={20} />} label={t("counselor.kpiAverageConfidence")} value={stats ? formatPercent(stats.average_confidence) : "-"} />
      </section>

      <div className="counselor-grid">
        <section className="panel">
          <div className="panel-heading">
            <h3>{t("counselor.priorityTitle")}</h3>
            <span>{t("counselor.warningsCount", { count: needsCounseling })}</span>
          </div>
          <div className="priority-list">
            <PriorityItem label={t("counselor.priorityLowConfidence")} value={stats?.low_confidence_count ?? 0} />
            <PriorityItem label={t("counselor.priorityWarnings")} value={stats?.warning_count ?? 0} />
            <PriorityItem
              label={t("counselor.priorityNoPrediction")}
              value={Math.max(students.length - (stats?.total_predictions ?? 0), 0)}
            />
          </div>
        </section>

        <section className="panel">
          <div className="panel-heading">
            <h3>{t("counselor.selectedStudentTitle")}</h3>
            <span>{selectedStudent?.class_name ?? "-"}</span>
          </div>
          {selectedStudent ? (
            <div className="selected-student">
              <strong>{selectedStudent.full_name}</strong>
              <span>
                {selectedStudent.student_code ?? t("counselor.missingCode")} ·{" "}
                {selectedStudent.school_name ?? t("counselor.missingSchool")}
              </span>
              <button type="button" onClick={onOpenDetail}>
                <FileText size={18} />
                {t("counselor.viewDetail")}
              </button>
            </div>
          ) : (
            <div className="empty-state">{t("counselor.noStudents")}</div>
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
  const { t } = useTranslation();
  return (
    <section className="panel">
      <div className="panel-heading">
        <div>
          <div className="eyebrow">{t("counselor.studentsListEyebrow")}</div>
          <h3>{t("counselor.studentsListTitle")}</h3>
        </div>
        <span>{t("counselor.studentsCountRatio", { current: students.length, total: allStudents.length })}</span>
      </div>

      <div className="filter-bar">
        <label className="search-box">
          <Search size={18} />
          <input
            value={query}
            onChange={(event) => onQuery(event.target.value)}
            placeholder={t("counselor.searchPlaceholder")}
          />
        </label>
        <select value={classFilter} onChange={(event) => onClassFilter(event.target.value)}>
          <option value="all">{t("counselor.filterAllClasses")}</option>
          {classes.map((className) => (
            <option value={className} key={className}>
              {className}
            </option>
          ))}
        </select>
        <select value={confidenceFilter} onChange={(event) => onConfidenceFilter(event.target.value as ConfidenceFilter)}>
          <option value="all">{t("counselor.filterAllStates")}</option>
          <option value="low">{t("counselor.filterDeepCounsel")}</option>
          <option value="withHistory">{t("counselor.filterWithHistory")}</option>
        </select>
      </div>

      <div className="admin-table">
        <div className="admin-table-head counselor-head">
          <span>{t("counselor.colCode")}</span>
          <span>{t("counselor.colName")}</span>
          <span>{t("counselor.colSchool")}</span>
          <span>{t("counselor.colClass")}</span>
          <span>{t("counselor.colActions")}</span>
        </div>
        {students.length === 0 && <div className="empty-state">{t("counselor.noMatchingStudents")}</div>}
        {students.map((student) => (
          <div className="admin-table-row counselor-head" key={student.id}>
            <span>{student.student_code ?? "-"}</span>
            <strong>{student.full_name}</strong>
            <span>{student.school_name ?? "-"}</span>
            <span>{student.class_name ?? "-"}</span>
            <button type="button" className="small-button" onClick={() => onSelect(student.id)}>
              {t("counselor.detailAction")}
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
  const { t, i18n } = useTranslation();
  const locale = i18n.resolvedLanguage === "en" ? "en-US" : "vi-VN";

  if (!student) {
    return <section className="panel empty-state">{t("counselor.noDetailStudent")}</section>;
  }

  return (
    <div className="counselor-detail-grid">
      <section className="panel">
        <div className="panel-heading">
          <div>
            <div className="eyebrow">{t("counselor.detailEyebrow")}</div>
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
          <dt>{t("counselor.colCode")}</dt>
          <dd>{student.student_code ?? "-"}</dd>
          <dt>{t("counselor.colSchool")}</dt>
          <dd>{student.school_name ?? "-"}</dd>
          <dt>{t("counselor.colClass")}</dt>
          <dd>{student.class_name ?? "-"}</dd>
          <dt>{t("counselor.profileLabel")}</dt>
          <dd>{t("counselor.profileFields", { count: Object.keys(student.profile_data ?? {}).length })}</dd>
        </dl>
      </section>

      <section className="panel">
        <div className="panel-heading">
          <h3>{t("counselor.historyTitle")}</h3>
          <span>{t("counselor.historyResultsCount", { count: history.length })}</span>
        </div>
        {loading && <div className="empty-state">{t("counselor.historyLoading")}</div>}
        {error && <div className="error">{error}</div>}
        {!loading && history.length === 0 && <div className="empty-state">{t("counselor.historyEmpty")}</div>}
        <div className="prediction-timeline">
          {history.map((prediction) => (
            <article className="timeline-card" key={prediction.prediction_id}>
              <div>
                <strong>{getCareerLabel(prediction.predicted_label, t, prediction.predicted_label_vi)}</strong>
                <span>
                  {new Date(prediction.created_at).toLocaleString(locale)} · {formatPercent(prediction.confidence)}
                </span>
              </div>
              {prediction.warning_flags.length > 0 && (
                <span className="status-pill">{t("counselor.needsReview")}</span>
              )}
              <ul>
                {prediction.explanation.positive.slice(0, 3).map((item) => (
                  <li key={item.feature}>
                    {getFeatureLabel(item.feature, item.display_name, i18n.resolvedLanguage ?? "vi")}
                  </li>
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
  const { t } = useTranslation();
  const latestLabel = latestPrediction
    ? getCareerLabel(latestPrediction.predicted_label, t, latestPrediction.predicted_label_vi)
    : t("counselor.notesNoPrediction");

  return (
    <section className="panel notes-panel">
      <div className="panel-heading">
        <div>
          <div className="eyebrow">{t("counselor.notesEyebrow")}</div>
          <h3>{student ? t("counselor.notesTitleWith", { name: student.full_name }) : t("counselor.notesTitle")}</h3>
        </div>
        <span>{latestLabel}</span>
      </div>
      <textarea
        value={note}
        onChange={(event) => onChange(event.target.value)}
        placeholder={t("counselor.notesPlaceholder")}
      />
      <div className="note-summary">
        <div>
          <strong>{t("counselor.notesLatestResult")}</strong>
          <span>
            {latestPrediction
              ? `${latestLabel} · ${formatPercent(latestPrediction.confidence)}`
              : t("counselor.notesNoData")}
          </span>
        </div>
        <div>
          <strong>{t("counselor.notesTodo")}</strong>
          <span>{t("counselor.notesTodoDetail")}</span>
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
