import { useNavigate } from "react-router";
import { Activity, CheckSquare, AlertTriangle, Clock, Sparkles, Bot, Download, Circle } from "lucide-react";

export function Dashboard() {
  const navigate = useNavigate();

  const metrics = [
    { label: "Plan Health Score", value: "87", subtext: "out of 100", icon: Activity, color: "green" },
    { label: "Pending Approvals", value: "3", icon: CheckSquare, color: "blue", badge: true },
    { label: "At-risk Tasks", value: "12", icon: AlertTriangle, color: "amber" },
    { label: "Overdue Tasks", value: "2", icon: Clock, color: "red" },
  ];

  const projects = [
    { name: "Marina Bay Infrastructure", id: "MBI-2026", progress: 92, status: "healthy" },
    { name: "Airport Expansion Phase 3", id: "AEP-2026", progress: 67, status: "at-risk" },
    { name: "Rail Network Upgrade", id: "RNU-2026", progress: 45, status: "healthy" },
    { name: "Smart City IoT Rollout", id: "SCI-2026", progress: 23, status: "critical" },
  ];

  const aiRisks = [
    {
      title: "Supply chain delay affecting 7 downstream tasks in AEP-2026",
      impact: "2-week delay risk if not addressed by May 10",
      severity: "high",
    },
    {
      title: "Jane Tan overloaded: 3 critical tasks overlapping in same week",
      impact: "Resource conflict may cause quality issues",
      severity: "high",
    },
    {
      title: "Foundation approval blocking 5 MBI tasks from starting",
      impact: "Critical path at risk if approval delayed beyond May 3",
      severity: "medium",
    },
    {
      title: "Budget variance detected in SCI-2026 sensor procurement",
      impact: "15% over projected cost, requires review",
      severity: "medium",
    },
  ];

  const agentActivity = [
    {
      action: "Extracted due date change from contractor email",
      time: "1h ago",
      status: "Awaiting Approval",
      statusColor: "amber",
      source: "email-contractor-apr27",
      priority: false,
    },
    {
      action: "Flagged supply chain risk from vendor communication",
      time: "2h ago",
      status: "High Priority",
      statusColor: "red",
      source: "email-vendor-steel",
      priority: true,
    },
    {
      action: "Sent clarification request via Teams re: HVAC task owner",
      time: "3h ago",
      status: "Awaiting Response",
      statusColor: "blue",
      source: "teams-engineering-channel",
      priority: false,
    },
    {
      action: "Approved baseline schedule update for RNU-2026",
      time: "4h ago",
      status: "Completed",
      statusColor: "green",
      source: "meeting-m090",
      priority: false,
    },
    {
      action: "Extracted 4 action items from project standup",
      time: "5h ago",
      status: "Awaiting Approval",
      statusColor: "amber",
      source: "meeting-m090",
      priority: false,
    },
  ];

  const requiresAction = [
    {
      title: "Due date change for Task #AEP-445",
      confidence: "High (95%)",
      source: "Email from contractor",
      id: "APP-001",
    },
    {
      title: "Owner reassignment for Task #MBI-223",
      confidence: "Medium (78%)",
      source: "Meeting notes M-088",
      id: "APP-002",
    },
    {
      title: "Status update for Task #SCI-089",
      confidence: "Low (62%)",
      source: "Slack #engineering",
      id: "APP-003",
    },
  ];

  const upcomingDeadlines = [
    { task: "Foundation structural assessment", project: "MBI-2026", person: "Jane Tan", initials: "JT", date: "Apr 30", imminent: true },
    { task: "Environmental impact review", project: "AEP-2026", person: "Robert Kim", initials: "RK", date: "May 02", imminent: true },
    { task: "Track alignment verification", project: "RNU-2026", person: "Sarah Johnson", initials: "SJ", date: "May 05", imminent: false },
  ];

  return (
    <div className="p-8">
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-slate-900 mb-1">Dashboard</h1>
          <p className="text-slate-600">Enterprise project oversight and AI insights</p>
        </div>
        <button className="flex items-center gap-2 bg-white border border-slate-200 text-slate-700 px-4 py-2 rounded-lg hover:bg-slate-50 transition-colors">
          <Download size={16} />
          Download Weekly Report
        </button>
      </div>

      <div className="grid grid-cols-4 gap-6 mb-6">
        {metrics.map((metric) => (
          <div key={metric.label} className="bg-white rounded-lg p-6 border border-slate-200 shadow-sm">
            <div className="flex items-start justify-between mb-4">
              <div
                className={`p-2 rounded-lg ${
                  metric.color === "green"
                    ? "bg-green-50"
                    : metric.color === "blue"
                    ? "bg-blue-50"
                    : metric.color === "amber"
                    ? "bg-amber-50"
                    : "bg-red-50"
                }`}
              >
                <metric.icon
                  className={
                    metric.color === "green"
                      ? "text-green-600"
                      : metric.color === "blue"
                      ? "text-blue-600"
                      : metric.color === "amber"
                      ? "text-amber-600"
                      : "text-red-600"
                  }
                  size={20}
                />
              </div>
              {metric.badge && (
                <span className="bg-red-500 text-white text-xs px-2 py-1 rounded-full">
                  {metric.value}
                </span>
              )}
            </div>
            <div className="text-3xl text-slate-900 mb-1">{metric.value}</div>
            <div className="text-sm text-slate-600">
              {metric.label}
              {metric.subtext && <span className="text-slate-500"> {metric.subtext}</span>}
            </div>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-3 gap-6" style={{ height: "600px" }}>
        <div className="flex flex-col gap-6">
          <div className="bg-white rounded-lg p-6 border border-slate-200 shadow-sm flex-1 overflow-auto">
            <h3 className="text-slate-900 mb-4">Project Health</h3>
            <div className="space-y-4">
              {projects.map((project) => (
                <div key={project.id}>
                  <div className="flex items-center justify-between mb-2">
                    <div className="flex-1">
                      <div className="text-sm text-slate-900">{project.name}</div>
                      <div className="text-xs text-slate-500">{project.id}</div>
                    </div>
                    <div
                      className={`text-sm px-2 py-1 rounded ${
                        project.status === "healthy"
                          ? "bg-green-50 text-green-700"
                          : project.status === "at-risk"
                          ? "bg-amber-50 text-amber-700"
                          : "bg-red-50 text-red-700"
                      }`}
                    >
                      {project.progress}%
                    </div>
                  </div>
                  <div className="w-full bg-slate-100 rounded-full h-2">
                    <div
                      className={`h-2 rounded-full ${
                        project.status === "healthy"
                          ? "bg-green-500"
                          : project.status === "at-risk"
                          ? "bg-amber-500"
                          : "bg-red-500"
                      }`}
                      style={{ width: `${project.progress}%` }}
                    />
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="bg-white rounded-lg p-6 border border-slate-200 shadow-sm flex-1 overflow-auto">
            <h3 className="text-slate-900 mb-4 flex items-center gap-2">
              <Sparkles size={16} className="text-[#14B8A6]" />
              Top Risks (AI Identified)
            </h3>
            <div className="space-y-3">
              {aiRisks.map((risk, idx) => (
                <div key={idx} className="flex gap-3">
                  <AlertTriangle
                    size={16}
                    className={`mt-0.5 flex-shrink-0 ${
                      risk.severity === "high" ? "text-red-500" : "text-amber-500"
                    }`}
                  />
                  <div>
                    <div className="text-sm text-slate-900 mb-1">{risk.title}</div>
                    <div className="text-xs text-slate-600">{risk.impact}</div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg border border-slate-200 shadow-sm flex flex-col">
          <div className="bg-slate-50 px-6 py-4 border-b border-slate-200">
            <h3 className="text-slate-900 flex items-center gap-2">
              <Bot size={16} className="text-[#14B8A6]" />
              Agent Activity Feed
            </h3>
          </div>
          <div className="p-6 flex-1 overflow-auto">
            <div className="relative">
              <div className="absolute left-2 top-0 bottom-0 w-0.5 bg-slate-200" />
              <div className="space-y-4">
                {agentActivity.map((activity, idx) => (
                  <div key={idx} className="relative pl-8">
                    <Circle
                      size={16}
                      className={`absolute left-0 top-0.5 ${
                        activity.statusColor === "green"
                          ? "fill-green-500 text-green-500"
                          : activity.statusColor === "blue"
                          ? "fill-blue-500 text-blue-500"
                          : activity.statusColor === "amber"
                          ? "fill-amber-500 text-amber-500"
                          : "fill-red-500 text-red-500"
                      }`}
                    />
                    <div>
                      <div className="text-xs text-slate-500 mb-1">{activity.time}</div>
                      <div className="text-sm text-slate-900 mb-1">{activity.action}</div>
                      <div className="flex items-center gap-2 flex-wrap">
                        {activity.priority && (
                          <span className="text-xs bg-red-50 text-red-700 px-2 py-0.5 rounded border border-red-200">
                            {activity.status}
                          </span>
                        )}
                        {!activity.priority && (
                          <span
                            className={`text-xs px-2 py-0.5 rounded border ${
                              activity.statusColor === "green"
                                ? "bg-green-50 text-green-700 border-green-200"
                                : activity.statusColor === "blue"
                                ? "bg-blue-50 text-blue-700 border-blue-200"
                                : activity.statusColor === "amber"
                                ? "bg-amber-50 text-amber-700 border-amber-200"
                                : "bg-red-50 text-red-700 border-red-200"
                            }`}
                          >
                            {activity.status}
                          </span>
                        )}
                        <button className="text-xs text-blue-600 hover:underline">
                          {activity.source}
                        </button>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>

        <div className="flex flex-col gap-6">
          <div className="bg-white rounded-lg border border-slate-200 shadow-sm flex flex-col" style={{ height: "calc(50% - 12px)" }}>
            <div className="bg-blue-50 px-6 py-4 border-b border-blue-100 flex items-center justify-between">
              <h3 className="text-slate-900">Requires Your Action</h3>
              <span className="bg-red-500 text-white text-xs px-2 py-1 rounded-full">
                {requiresAction.length}
              </span>
            </div>
            <div className="p-6 flex-1 flex flex-col justify-between">
              <div className="border border-slate-200 rounded-lg p-4">
                <div className="text-sm text-slate-900 mb-2">{requiresAction[0].title}</div>
                <div className="flex items-center gap-2 mb-3">
                  <span className="text-xs bg-green-50 text-green-700 px-2 py-1 rounded border border-green-200">
                    {requiresAction[0].confidence}
                  </span>
                </div>
                <div className="text-xs text-slate-600 mb-3">{requiresAction[0].source}</div>
                <div className="text-xs text-slate-500 mb-3">+ {requiresAction.length - 1} more pending</div>
                <button
                  onClick={() => navigate("/approval")}
                  className="w-full bg-[#14B8A6] text-white text-sm px-3 py-2 rounded-lg hover:bg-[#0F9488] transition-colors"
                >
                  View All Approvals
                </button>
              </div>
            </div>
          </div>

          <div className="bg-white rounded-lg p-6 border border-slate-200 shadow-sm flex flex-col" style={{ height: "calc(50% - 12px)" }}>
            <h3 className="text-slate-900 mb-4">Upcoming Deadlines</h3>
            <div className="space-y-3 flex-1">
              {upcomingDeadlines.map((deadline, idx) => (
                <div key={idx}>
                  <div className="flex items-start justify-between mb-1">
                    <div className="flex-1">
                      <div className="text-sm text-slate-900">{deadline.task}</div>
                      <div className="text-xs text-slate-500 mt-1">{deadline.project}</div>
                    </div>
                    <div className="w-7 h-7 rounded-full bg-slate-200 flex items-center justify-center text-xs text-slate-700 flex-shrink-0 ml-2">
                      {deadline.initials}
                    </div>
                  </div>
                  <div
                    className={`text-xs ${
                      deadline.imminent ? "text-red-600" : "text-slate-600"
                    }`}
                  >
                    Due {deadline.date}
                  </div>
                  {idx < upcomingDeadlines.length - 1 && (
                    <div className="border-b border-slate-100 mt-3" />
                  )}
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
