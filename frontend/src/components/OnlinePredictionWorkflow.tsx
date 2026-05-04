const lanes = [
  { title: "User", subtitle: "", x: 95, color: "#2563eb" },
  { title: "Frontend", subtitle: "React/Vite", x: 330, color: "#2563eb" },
  { title: "FastAPI", subtitle: "Backend", x: 580, color: "#0ea5a8" },
  { title: "Auth/RBAC", subtitle: "", x: 815, color: "#0ea5a8" },
  { title: "PostgreSQL", subtitle: "", x: 1050, color: "#2f9461" },
  { title: "AI Runtime", subtitle: "HXAIB-XGB", x: 1300, color: "#6d3fc8" },
  { title: "XAI Reports", subtitle: "", x: 1550, color: "#f59e0b" },
];

const messages = [
  { from: 180, to: 315, y: 245, label: "Enter profile / submit prediction request", color: "#2563eb" },
  { from: 395, to: 545, y: 322, label: "POST /api/v1/predictions", color: "#2563eb" },
  { from: 665, to: 775, y: 405, label: "Validate JWT, role, and access rights", color: "#0ea5a8" },
  { from: 775, to: 665, y: 455, label: "Allow or reject", color: "#0ea5a8" },
  { from: 665, to: 990, y: 530, label: "Fetch student, survey_response, active model", color: "#2f9461" },
  { from: 990, to: 665, y: 580, label: "Return profile + features + model_version", color: "#2f9461" },
  { from: 665, to: 1220, y: 675, label: "predict(features)", color: "#6d3fc8" },
  { from: 1535, to: 1440, y: 780, label: "positive/negative factors", color: "#f59e0b" },
  { from: 1395, to: 1535, y: 730, label: "Generate local explanation: top feature impact", color: "#f59e0b" },
  { from: 1220, to: 665, y: 870, label: "Prediction payload: label, probability, warning, XAI", color: "#6d3fc8" },
  { from: 665, to: 990, y: 940, label: "Persist prediction_results + xai_explanations", color: "#2f9461" },
  { from: 545, to: 395, y: 995, label: "JSON result", color: "#2563eb" },
  { from: 315, to: 180, y: 1055, label: "Display label, probabilities, XAI, recommendation", color: "#2563eb" },
];

const noteCards = [
  {
    x: 120,
    y: 1110,
    width: 520,
    color: "#0ea5a8",
    title: "Control Gate",
    text: "The backend coordinates authentication, request normalization, AI calls, persistence, and a stable frontend contract.",
  },
  {
    x: 705,
    y: 1110,
    width: 520,
    color: "#dc4545",
    title: "Confidence Warning",
    text: "low_confidence when confidence < 0.55; ambiguous_top_classes when the top-2 margin < 0.10.",
    danger: true,
  },
  {
    x: 1290,
    y: 1110,
    width: 410,
    color: "#2f9461",
    title: "Traceability",
    text: "Each result is linked to student_id, survey_response_id, model_version, input snapshot, and explanation.",
  },
];

export function OnlinePredictionWorkflow() {
  return (
    <section className="panel workflow-panel">
      <div className="panel-heading workflow-heading">
        <div>
          <div className="eyebrow">Prediction flow</div>
          <h3>Online prediction workflow and JSON response</h3>
          <p className="muted">
            Sequence flow from web action to FastAPI, PostgreSQL, AI runtime, XAI generation, and final result display.
          </p>
        </div>
        <span>Code-rendered SVG</span>
      </div>

      <div className="workflow-scroll" aria-label="Online prediction workflow diagram">
        <svg className="workflow-svg" viewBox="0 0 1820 1260" role="img">
          <title>Online Prediction Workflow and JSON Response</title>
          <defs>
            <filter id="workflowShadow" x="-10%" y="-10%" width="130%" height="140%">
              <feDropShadow dx="6" dy="8" stdDeviation="0" floodColor="#cbd5e1" floodOpacity="0.85" />
            </filter>
            <marker id="arrowBlue" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse">
              <path d="M 0 0 L 10 5 L 0 10 z" fill="#2563eb" />
            </marker>
            <marker id="arrowTeal" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse">
              <path d="M 0 0 L 10 5 L 0 10 z" fill="#0ea5a8" />
            </marker>
            <marker id="arrowGreen" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse">
              <path d="M 0 0 L 10 5 L 0 10 z" fill="#2f9461" />
            </marker>
            <marker id="arrowPurple" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse">
              <path d="M 0 0 L 10 5 L 0 10 z" fill="#6d3fc8" />
            </marker>
            <marker id="arrowAmber" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse">
              <path d="M 0 0 L 10 5 L 0 10 z" fill="#f59e0b" />
            </marker>
          </defs>

          {lanes.map((lane) => (
            <g key={lane.title}>
              <line x1={lane.x + 80} y1="122" x2={lane.x + 80} y2="1090" stroke="#b7c7d9" strokeWidth="2" strokeDasharray="14 14" />
              <rect x={lane.x} y="50" width="180" height="64" rx="14" fill="#ffffff" stroke="#b7c7d9" filter="url(#workflowShadow)" />
              <rect x={lane.x} y="50" width="12" height="64" rx="2" fill={lane.color} />
              <text x={lane.x + 90} y={lane.subtitle ? 82 : 90} textAnchor="middle" className="workflow-lane-title">
                {lane.title}
              </text>
              {lane.subtitle && (
                <text x={lane.x + 90} y="102" textAnchor="middle" className="workflow-lane-subtitle">
                  {lane.subtitle}
                </text>
              )}
            </g>
          ))}

          {messages.map((message) => (
            <WorkflowMessage key={`${message.label}-${message.y}`} {...message} />
          ))}

          <g>
            <rect x="1215" y="704" width="190" height="56" rx="14" fill="#f3edff" stroke="#6d3fc8" />
            <text x="1310" y="730" textAnchor="middle" fill="#6d3fc8" className="workflow-callout-title">
              Validate + normalize
            </text>
            <text x="1310" y="750" textAnchor="middle" fill="#3f345f" className="workflow-callout-subtitle">
              preprocess + predict_proba
            </text>
          </g>

          {noteCards.map((card) => (
            <g key={card.title}>
              <rect x={card.x} y={card.y} width={card.width} height="120" rx="18" fill={card.danger ? "#fff1f2" : "#ffffff"} stroke="#b7c7d9" filter="url(#workflowShadow)" />
              <rect x={card.x} y={card.y} width="12" height="120" rx="6" fill={card.color} />
              <text x={card.x + 36} y={card.y + 42} className="workflow-note-title">
                {card.title}
              </text>
              <foreignObject x={card.x + 36} y={card.y + 58} width={card.width - 70} height="52">
                <p className="workflow-note-text">{card.text}</p>
              </foreignObject>
            </g>
          ))}
        </svg>
      </div>
    </section>
  );
}

function WorkflowMessage({
  from,
  to,
  y,
  label,
  color,
}: {
  from: number;
  to: number;
  y: number;
  label: string;
  color: string;
}) {
  const marker = color === "#0ea5a8" ? "arrowTeal" : color === "#2f9461" ? "arrowGreen" : color === "#6d3fc8" ? "arrowPurple" : color === "#f59e0b" ? "arrowAmber" : "arrowBlue";
  const labelX = Math.min(from, to) + 16;

  return (
    <g>
      <text x={labelX} y={y - 12} fill={color} className="workflow-message-label">
        {label}
      </text>
      <line x1={from} y1={y} x2={to} y2={y} stroke={color} strokeWidth="3" markerEnd={`url(#${marker})`} />
    </g>
  );
}
