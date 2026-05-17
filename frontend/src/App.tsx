import {
  BarChart3,
  BookOpenCheck,
  ClipboardCheck,
  FileText,
  History,
  LayoutDashboard,
  LogOut,
  Settings2,
  ShieldCheck,
  UserRound,
  UsersRound,
} from "lucide-react";
import { useEffect, useMemo, useState, type ReactNode } from "react";
import { useTranslation } from "react-i18next";
import { getAdminStatistics, listModelVersions, type AdminStatistics, type ModelVersion } from "./api/admin.api";
import { getCurrentUser, login } from "./api/auth.api";
import { clearAccessToken, getAccessToken } from "./api/client";
import { createPrediction, createRecommendation } from "./api/predictions.api";
import { listStudents, type Student } from "./api/students.api";
import { getActiveSurveyTemplate } from "./api/survey.api";
import { LanguageSwitcher } from "./components/LanguageSwitcher";
import { getCareerLabel } from "./constants/careerLabels";
import { translateApiError } from "./constants/errorMessages";
import { AdminDashboard } from "./features/admin/AdminDashboard";
import { CounselorDashboard } from "./features/counselor-dashboard/CounselorDashboard";
import { PredictionResultView } from "./features/prediction-result/PredictionResultView";
import { SurveyWizard } from "./features/survey/SurveyWizard";
import type { User } from "./types/api";
import type { PredictionResult, RecommendationResult } from "./types/prediction";
import type { SurveyTemplate } from "./types/survey";

type StudentStep = "profile" | "survey" | "result" | "history";
type AdminStep = "overview" | "users" | "survey" | "careers" | "models" | "logs";
type CounselorStep = "overview" | "students" | "detail" | "notes";

interface StudentProfileDraft {
  fullName: string;
  studentCode: string;
  schoolName: string;
  className: string;
  targetGrade: string;
  counselorNote: string;
}

const APP_UI_VERSION = "ui-vi-steps-2026-04-26";

function buildDefaultProfile(t: ReturnType<typeof useTranslation>["t"]): StudentProfileDraft {
  return {
    fullName: t("studentProfile.defaultFullName"),
    studentCode: t("studentProfile.defaultStudentCode"),
    schoolName: t("studentProfile.defaultSchoolName"),
    className: t("studentProfile.defaultClassName"),
    targetGrade: "12",
    counselorNote: t("studentProfile.defaultCounselorNote"),
  };
}

export default function App() {
  const { t } = useTranslation();
  const [user, setUser] = useState<User | null>(null);
  const [template, setTemplate] = useState<SurveyTemplate | null>(null);
  const [values, setValues] = useState<Record<string, unknown>>({});
  const [profile, setProfile] = useState<StudentProfileDraft>(() => readLocal("student_profile", buildDefaultProfile(t)));
  const [prediction, setPrediction] = useState<PredictionResult | null>(null);
  const [recommendation, setRecommendation] = useState<RecommendationResult | null>(null);
  const [predictionHistory, setPredictionHistory] = useState<PredictionResult[]>(() => readLocal("prediction_history", []));
  const [adminStats, setAdminStats] = useState<AdminStatistics | null>(null);
  const [modelVersions, setModelVersions] = useState<ModelVersion[]>([]);
  const [students, setStudents] = useState<Student[]>([]);
  const [studentStep, setStudentStep] = useState<StudentStep>("profile");
  const [adminStep, setAdminStep] = useState<AdminStep>("overview");
  const [counselorStep, setCounselorStep] = useState<CounselorStep>("overview");
  const [loading, setLoading] = useState(true);
  const [workspaceLoading, setWorkspaceLoading] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function bootstrap() {
      if (localStorage.getItem("app_ui_version") !== APP_UI_VERSION) {
        clearAccessToken();
        localStorage.removeItem("survey_draft");
        localStorage.removeItem("prediction_history");
        localStorage.setItem("app_ui_version", APP_UI_VERSION);
      }

      if (!getAccessToken()) {
        setLoading(false);
        return;
      }
      try {
        setUser(await getCurrentUser());
      } catch {
        clearAccessToken();
      } finally {
        setLoading(false);
      }
    }
    void bootstrap();
  }, []);

  useEffect(() => {
    if (!user) {
      return;
    }

    setTemplate(null);
    setPrediction(null);
    setRecommendation(null);
    setAdminStats(null);
    setModelVersions([]);
    setStudents([]);
    setError(null);
    setWorkspaceLoading(true);

    async function loadRoleWorkspace(activeUser: User) {
      if (activeUser.role === "student") {
        setStudentStep("profile");
        const activeTemplate = await getActiveSurveyTemplate();
        setTemplate(activeTemplate);
        const draft = localStorage.getItem("survey_draft");
        if (draft) {
          setValues(JSON.parse(draft) as Record<string, unknown>);
          return;
        }
        const defaults = buildSurveyDefaults(activeTemplate);
        setValues(defaults);
        localStorage.setItem("survey_draft", JSON.stringify(defaults));
        return;
      }

      const [stats, studentRows, models, activeTemplate] = await Promise.all([
        getAdminStatistics(),
        listStudents(),
        listModelVersions(),
        getActiveSurveyTemplate(),
      ]);
      setAdminStats(stats);
      setStudents(studentRows);
      setModelVersions(models);
      setTemplate(activeTemplate);
      setAdminStep("overview");
      setCounselorStep("overview");
    }

    void loadRoleWorkspace(user)
      .catch((caught: unknown) => setError(translateApiError(caught, t)))
      .finally(() => setWorkspaceLoading(false));
  }, [user, t]);

  const roleName = useMemo(() => (user ? t(`roles.${user.role}`) : ""), [user, t]);

  async function handleLogin(email: string, password: string) {
    setError(null);
    setLoading(true);
    try {
      setUser(await login(email, password));
    } catch (caught) {
      setError(translateApiError(caught, t, t("common.errorBackendLogin")));
    } finally {
      setLoading(false);
    }
  }

  function updateSurveyValue(name: string, value: unknown) {
    setValues((current) => {
      const next = { ...current, [name]: value };
      localStorage.setItem("survey_draft", JSON.stringify(next));
      return next;
    });
  }

  function updateProfile(nextProfile: StudentProfileDraft) {
    setProfile(nextProfile);
    localStorage.setItem("student_profile", JSON.stringify(nextProfile));
  }

  async function submitPrediction() {
    if (!template) {
      return;
    }
    setSubmitting(true);
    setError(null);
    setRecommendation(null);
    try {
      const result = await createPrediction(values, template.feature_set_version);
      setPrediction(result);
      setStudentStep("result");
      setPredictionHistory((current) => {
        const next = [result, ...current.filter((item) => item.prediction_id !== result.prediction_id)].slice(0, 8);
        localStorage.setItem("prediction_history", JSON.stringify(next));
        return next;
      });
      localStorage.setItem("survey_draft", JSON.stringify(values));
    } catch (caught) {
      setError(translateApiError(caught, t));
    } finally {
      setSubmitting(false);
    }
  }

  async function loadRecommendation() {
    if (!prediction) {
      return;
    }
    setRecommendation(await createRecommendation(prediction.prediction_id));
  }

  function logout() {
    clearAccessToken();
    setUser(null);
    setTemplate(null);
    setAdminStats(null);
    setModelVersions([]);
    setStudents([]);
    setPrediction(null);
    setRecommendation(null);
    setError(null);
  }

  if (loading) {
    return (
      <main className="shell loading-shell">
        <LanguageSwitcher className="floating-language" />
        {t("common.loading")}
      </main>
    );
  }

  if (!user) {
    return <LoginScreen error={error} onLogin={handleLogin} />;
  }

  return (
    <main className="shell">
      <header className="app-header">
        <div>
          <div className="eyebrow">{t("common.appEyebrow")}</div>
          <h1>{t("common.workspaceTitle")}</h1>
        </div>
        <div className="user-box">
          <LanguageSwitcher />
          <UserRound size={18} />
          <span>
            {user.full_name} · {roleName}
          </span>
          <button
            type="button"
            className="icon-button"
            onClick={logout}
            aria-label={t("common.logout")}
            title={t("common.logout")}
          >
            <LogOut size={18} />
          </button>
        </div>
      </header>

      <RoleNavigation
        role={user.role}
        studentStep={studentStep}
        adminStep={adminStep}
        counselorStep={counselorStep}
        onStudentStep={setStudentStep}
        onAdminStep={setAdminStep}
        onCounselorStep={setCounselorStep}
      />

      {error && <div className="error">{error}</div>}
      {workspaceLoading && (
        <div className="panel loading-panel">
          {t("common.loadingRoleWorkspace", { role: roleName.toLowerCase() })}
        </div>
      )}

      {user.role === "admin" && (
        <AdminDashboard
          activeView={adminStep}
          stats={adminStats}
          students={students}
          modelVersions={modelVersions}
          template={template}
        />
      )}

      {user.role === "counselor" && (
        <CounselorDashboard
          activeView={counselorStep}
          students={students}
          stats={adminStats}
          onOpenDetail={() => setCounselorStep("detail")}
        />
      )}

      {user.role === "student" && template && (
        <StudentWorkspace
          step={studentStep}
          template={template}
          values={values}
          profile={profile}
          prediction={prediction}
          predictionHistory={predictionHistory}
          recommendation={recommendation}
          submitting={submitting}
          onStep={setStudentStep}
          onProfileChange={updateProfile}
          onSurveyChange={updateSurveyValue}
          onSubmitPrediction={submitPrediction}
          onRecommend={() => void loadRecommendation().catch((caught) => setError(translateApiError(caught, t)))}
          onOpenPrediction={(item) => {
            setPrediction(item);
            setRecommendation(null);
            setStudentStep("result");
          }}
        />
      )}
    </main>
  );
}

function RoleNavigation({
  role,
  studentStep,
  adminStep,
  counselorStep,
  onStudentStep,
  onAdminStep,
  onCounselorStep,
}: {
  role: User["role"];
  studentStep: StudentStep;
  adminStep: AdminStep;
  counselorStep: CounselorStep;
  onStudentStep: (step: StudentStep) => void;
  onAdminStep: (step: AdminStep) => void;
  onCounselorStep: (step: CounselorStep) => void;
}) {
  const { t } = useTranslation();
  if (role === "student") {
    return (
      <nav className="role-nav" aria-label={t("nav.studentAria")}>
        <NavButton active={studentStep === "profile"} icon={<UserRound size={17} />} label={t("nav.studentProfile")} onClick={() => onStudentStep("profile")} />
        <NavButton active={studentStep === "survey"} icon={<ClipboardCheck size={17} />} label={t("nav.studentSurvey")} onClick={() => onStudentStep("survey")} />
        <NavButton active={studentStep === "result"} icon={<BarChart3 size={17} />} label={t("nav.studentResult")} onClick={() => onStudentStep("result")} />
        <NavButton active={studentStep === "history"} icon={<History size={17} />} label={t("nav.studentHistory")} onClick={() => onStudentStep("history")} />
      </nav>
    );
  }

  if (role === "counselor") {
    return (
      <nav className="role-nav" aria-label={t("nav.counselorAria")}>
        <NavButton active={counselorStep === "overview"} icon={<LayoutDashboard size={17} />} label={t("nav.counselorOverview")} onClick={() => onCounselorStep("overview")} />
        <NavButton active={counselorStep === "students"} icon={<UsersRound size={17} />} label={t("nav.counselorStudents")} onClick={() => onCounselorStep("students")} />
        <NavButton active={counselorStep === "detail"} icon={<FileText size={17} />} label={t("nav.counselorDetail")} onClick={() => onCounselorStep("detail")} />
        <NavButton active={counselorStep === "notes"} icon={<BookOpenCheck size={17} />} label={t("nav.counselorNotes")} onClick={() => onCounselorStep("notes")} />
      </nav>
    );
  }

  return (
    <nav className="role-nav" aria-label={t("nav.adminAria")}>
      <NavButton active={adminStep === "overview"} icon={<LayoutDashboard size={17} />} label={t("nav.adminOverview")} onClick={() => onAdminStep("overview")} />
      <NavButton active={adminStep === "users"} icon={<UsersRound size={17} />} label={t("nav.adminUsers")} onClick={() => onAdminStep("users")} />
      <NavButton active={adminStep === "survey"} icon={<ClipboardCheck size={17} />} label={t("nav.adminSurvey")} onClick={() => onAdminStep("survey")} />
      <NavButton active={adminStep === "careers"} icon={<BookOpenCheck size={17} />} label={t("nav.adminCareers")} onClick={() => onAdminStep("careers")} />
      <NavButton active={adminStep === "models"} icon={<Settings2 size={17} />} label={t("nav.adminModels")} onClick={() => onAdminStep("models")} />
      <NavButton active={adminStep === "logs"} icon={<History size={17} />} label={t("nav.adminLogs")} onClick={() => onAdminStep("logs")} />
    </nav>
  );
}

function NavButton({ active, icon, label, onClick }: { active: boolean; icon: ReactNode; label: string; onClick: () => void }) {
  return (
    <button type="button" className={active ? "nav-button active" : "nav-button"} onClick={onClick}>
      {icon}
      <span>{label}</span>
    </button>
  );
}

function StudentWorkspace({
  step,
  template,
  values,
  profile,
  prediction,
  predictionHistory,
  recommendation,
  submitting,
  onStep,
  onProfileChange,
  onSurveyChange,
  onSubmitPrediction,
  onRecommend,
  onOpenPrediction,
}: {
  step: StudentStep;
  template: SurveyTemplate;
  values: Record<string, unknown>;
  profile: StudentProfileDraft;
  prediction: PredictionResult | null;
  predictionHistory: PredictionResult[];
  recommendation: RecommendationResult | null;
  submitting: boolean;
  onStep: (step: StudentStep) => void;
  onProfileChange: (profile: StudentProfileDraft) => void;
  onSurveyChange: (name: string, value: unknown) => void;
  onSubmitPrediction: () => void;
  onRecommend: () => void;
  onOpenPrediction: (prediction: PredictionResult) => void;
}) {
  if (step === "profile") {
    return <StudentProfileView profile={profile} template={template} onChange={onProfileChange} onNext={() => onStep("survey")} />;
  }

  if (step === "history") {
    return <StudentHistoryView history={predictionHistory} onOpen={onOpenPrediction} onStartSurvey={() => onStep("survey")} />;
  }

  if (step === "result") {
    if (!prediction) {
      return <EmptyResult onStartSurvey={() => onStep("survey")} />;
    }
    return <PredictionResultView prediction={prediction} recommendation={recommendation} onRecommend={onRecommend} />;
  }

  return (
    <SurveyWizard
      template={template}
      values={values}
      submitting={submitting}
      onChange={onSurveyChange}
      onSubmit={onSubmitPrediction}
    />
  );
}

function StudentProfileView({
  profile,
  template,
  onChange,
  onNext,
}: {
  profile: StudentProfileDraft;
  template: SurveyTemplate;
  onChange: (profile: StudentProfileDraft) => void;
  onNext: () => void;
}) {
  const { t } = useTranslation();
  function update<K extends keyof StudentProfileDraft>(key: K, value: StudentProfileDraft[K]) {
    onChange({ ...profile, [key]: value });
  }

  const fieldCount = template.sections.reduce((sum, section) => sum + section.fields.length, 0);

  return (
    <section className="student-profile-grid">
      <div className="panel student-profile-main">
        <div className="eyebrow">{t("studentProfile.eyebrow")}</div>
        <h2>{t("studentProfile.title")}</h2>
        <p className="muted">{t("studentProfile.description")}</p>
        <div className="profile-form">
          <label className="field">
            <span>{t("studentProfile.fullName")}</span>
            <input value={profile.fullName} onChange={(event) => update("fullName", event.target.value)} />
          </label>
          <label className="field">
            <span>{t("studentProfile.studentCode")}</span>
            <input value={profile.studentCode} onChange={(event) => update("studentCode", event.target.value)} />
          </label>
          <label className="field">
            <span>{t("studentProfile.schoolName")}</span>
            <input value={profile.schoolName} onChange={(event) => update("schoolName", event.target.value)} />
          </label>
          <label className="field">
            <span>{t("studentProfile.className")}</span>
            <input value={profile.className} onChange={(event) => update("className", event.target.value)} />
          </label>
          <label className="field">
            <span>{t("studentProfile.targetGrade")}</span>
            <select value={profile.targetGrade} onChange={(event) => update("targetGrade", event.target.value)}>
              <option value="10">{t("studentProfile.grade10")}</option>
              <option value="11">{t("studentProfile.grade11")}</option>
              <option value="12">{t("studentProfile.grade12")}</option>
            </select>
          </label>
          <label className="field profile-note">
            <span>{t("studentProfile.counselorNote")}</span>
            <textarea value={profile.counselorNote} onChange={(event) => update("counselorNote", event.target.value)} />
          </label>
        </div>
        <div className="actions inline-actions">
          <button type="button" onClick={onNext}>
            <ClipboardCheck size={18} />
            {t("studentProfile.goToSurvey")}
          </button>
        </div>
      </div>

      <aside className="panel profile-side">
        <h3>{t("studentProfile.sideTitle")}</h3>
        <dl className="admin-definition">
          <dt>{t("studentProfile.sideTemplate")}</dt>
          <dd>{template.template_id}</dd>
          <dt>{t("studentProfile.sideFeatureSet")}</dt>
          <dd>{template.feature_set_version}</dd>
          <dt>{t("studentProfile.sideModel")}</dt>
          <dd>{template.model_version}</dd>
          <dt>{t("studentProfile.sideSections")}</dt>
          <dd>{template.sections.length}</dd>
          <dt>{t("studentProfile.sideFields")}</dt>
          <dd>{fieldCount}</dd>
        </dl>
        <div className="notice">{t("studentProfile.disclaimer")}</div>
      </aside>
    </section>
  );
}

function StudentHistoryView({
  history,
  onOpen,
  onStartSurvey,
}: {
  history: PredictionResult[];
  onOpen: (prediction: PredictionResult) => void;
  onStartSurvey: () => void;
}) {
  const { t, i18n } = useTranslation();
  const locale = i18n.resolvedLanguage === "en" ? "en-US" : "vi-VN";
  return (
    <section className="panel">
      <div className="panel-heading">
        <div>
          <div className="eyebrow">{t("studentHistory.eyebrow")}</div>
          <h3>{t("studentHistory.title")}</h3>
        </div>
        <button type="button" onClick={onStartSurvey}>
          <ClipboardCheck size={18} />
          {t("studentHistory.startSurvey")}
        </button>
      </div>
      {history.length === 0 ? (
        <div className="empty-state">{t("studentHistory.empty")}</div>
      ) : (
        <div className="history-list">
          {history.map((item) => (
            <button type="button" className="history-row" key={item.prediction_id} onClick={() => onOpen(item)}>
              <span>{new Date(item.created_at).toLocaleString(locale)}</span>
              <strong>{getCareerLabel(item.predicted_label, t, item.predicted_label_vi)}</strong>
              <em>{formatPercent(item.confidence)}</em>
            </button>
          ))}
        </div>
      )}
    </section>
  );
}

function EmptyResult({ onStartSurvey }: { onStartSurvey: () => void }) {
  const { t } = useTranslation();
  return (
    <section className="panel empty-result">
      <BarChart3 size={28} />
      <h2>{t("emptyResult.title")}</h2>
      <p>{t("emptyResult.description")}</p>
      <button type="button" onClick={onStartSurvey}>
        <ClipboardCheck size={18} />
        {t("emptyResult.openSurvey")}
      </button>
    </section>
  );
}

function LoginScreen({ error, onLogin }: { error: string | null; onLogin: (email: string, password: string) => void }) {
  const { t } = useTranslation();
  const [email, setEmail] = useState("student@example.com");
  const [password, setPassword] = useState("student123");

  return (
    <main className="login-screen">
      <LanguageSwitcher className="floating-language" />
      <form
        className="login-panel"
        onSubmit={(event) => {
          event.preventDefault();
          onLogin(email, password);
        }}
      >
        <div className="eyebrow">{t("auth.eyebrow")}</div>
        <h1>{t("auth.title")}</h1>
        <p>{t("auth.description")}</p>

        {error && <div className="error">{error}</div>}
        <label>
          {t("auth.email")}
          <input value={email} onChange={(event) => setEmail(event.target.value)} />
        </label>
        <label>
          {t("auth.password")}
          <input type="password" value={password} onChange={(event) => setPassword(event.target.value)} />
        </label>
        <button type="submit">
          <ShieldCheck size={18} />
          {t("auth.submit")}
        </button>
      </form>
    </main>
  );
}

function buildSurveyDefaults(template: SurveyTemplate): Record<string, unknown> {
  const defaults: Record<string, unknown> = {};
  template.sections.flatMap((section) => section.fields).forEach((field) => {
    defaults[field.name] = field.type === "scale_1_5" ? 3 : "";
  });
  return defaults;
}

function readLocal<T>(key: string, fallback: T): T {
  try {
    const raw = localStorage.getItem(key);
    return raw ? (JSON.parse(raw) as T) : fallback;
  } catch {
    return fallback;
  }
}

function formatPercent(value: number): string {
  if (!Number.isFinite(value)) {
    return "-";
  }
  return `${Math.round(value * 1000) / 10}%`;
}
