import { useState } from "react";
import { Check, X, MessageCircle, ExternalLink, TrendingUp, Info, Sparkles, Send, Bot, User, FileText } from "lucide-react";
import { GanttChart } from "../components/GanttChart";

export function Approval() {
  const [filter, setFilter] = useState<"pending" | "approved" | "rejected">("pending");
  const [selectedCard, setSelectedCard] = useState<string | null>(null);
  const [rightPanelType, setRightPanelType] = useState<"source" | "clarification" | "history">("source");
  const [showSimulateImpact, setShowSimulateImpact] = useState<string | null>(null);
  const [showRejectReason, setShowRejectReason] = useState<string | null>(null);
  const [clarificationInput, setClarificationInput] = useState("");
  const [clarificationMessages, setClarificationMessages] = useState([
    {
      role: "assistant",
      content: "I detected this change from the contractor email. Can you confirm the steel delivery delay is acceptable?",
      timestamp: "10:30 AM",
    },
  ]);

  const projectTasks = [
    {
      id: "AEP-445",
      title: "Foundation structural assessment",
      startDate: new Date(2026, 3, 15),
      endDate: new Date(2026, 3, 28),
      progress: 75,
      status: "on-track" as const,
      isCriticalPath: true,
      dependencies: [],
      owner: "Jane Tan",
    },
    {
      id: "AEP-450",
      title: "Concrete pouring - Block 3A",
      startDate: new Date(2026, 3, 29),
      endDate: new Date(2026, 4, 8),
      progress: 0,
      status: "on-track" as const,
      dependencies: ["AEP-445"],
      owner: "Robert Kim",
    },
    {
      id: "AEP-467",
      title: "Rebar installation verification",
      startDate: new Date(2026, 4, 9),
      endDate: new Date(2026, 4, 15),
      progress: 0,
      status: "on-track" as const,
      dependencies: ["AEP-450"],
      owner: "Sarah Johnson",
    },
    {
      id: "AEP-482",
      title: "Quality inspection final sign-off",
      startDate: new Date(2026, 4, 16),
      endDate: new Date(2026, 4, 20),
      progress: 0,
      status: "on-track" as const,
      dependencies: ["AEP-467"],
      owner: "Michael Lee",
    },
  ];

  const pendingApprovals = [
    {
      id: "APP-001",
      taskTitle: "Foundation structural assessment",
      taskId: "AEP-445",
      projectId: "AEP-2026",
      changeType: "Due Date Change",
      riskLevel: "HIGH",
      riskEmoji: "🔴",
      riskDescription: "Critical Path",
      confidence: "High (95%)",
      confidenceTooltip: "mentioned in 2 sources: email + meeting notes M-088",
      sourceRef: "email-contractor-2026-04-27",
      why: "Contractor reported steel delivery delay from supplier affecting foundation work timeline",
      evidence: "Contractor reports: 'Steel delivery delayed by supplier. Requesting 1-week extension for foundation work completion.'",
      interpretation: "AI detected explicit request for deadline extension due to material supply chain issue. Cross-referenced with vendor communication confirming delay. Recommended approval with impact assessment.",
      currentBaseline: {
        status: "In Progress",
        dueDate: "Apr 28, 2026",
        owner: "Jane Tan",
      },
      proposedUpdate: {
        status: "In Progress",
        dueDate: "May 05, 2026",
        owner: "Jane Tan",
        downstreamImpact: "7 tasks dependent on completion; 2-week buffer still available",
      },
      impact: {
        affectedTasks: ["AEP-450", "AEP-467", "AEP-482"],
        projectDelay: "3 days",
      },
    },
    {
      id: "APP-002",
      taskTitle: "Environmental impact review",
      taskId: "MBI-223",
      projectId: "MBI-2026",
      changeType: "Owner Reassignment",
      riskLevel: "MEDIUM",
      riskEmoji: "🟡",
      riskDescription: "Resource Allocation",
      confidence: "Medium (78%)",
      confidenceTooltip: "mentioned in 1 source: meeting notes M-088",
      sourceRef: "meeting-m088-2026-04-27",
      why: "Team meeting identified resource overload for current owner and capacity available with proposed new owner",
      evidence: "Meeting notes (Apr 27): 'Robert overloaded with AEP tasks. Jane to take over MBI-223 structural review.'",
      interpretation: "AI identified workload balancing decision in team meeting. Robert Kim has 12 active tasks vs Jane Tan with 8 tasks. Reassignment aligns with capacity optimization.",
      currentBaseline: {
        status: "Not Started",
        dueDate: "May 10, 2026",
        owner: "Robert Kim",
      },
      proposedUpdate: {
        status: "In Progress",
        dueDate: "May 10, 2026",
        owner: "Jane Tan",
        downstreamImpact: "No dependent tasks affected",
      },
      impact: {
        affectedTasks: [],
        projectDelay: "0 days",
      },
    },
    {
      id: "APP-003",
      taskTitle: "Sensor installation - Zone 4",
      taskId: "SCI-089",
      projectId: "SCI-2026",
      changeType: "Status Update",
      riskLevel: "HIGH",
      riskEmoji: "🔴",
      riskDescription: "Blocking Issue",
      confidence: "Low (62%)",
      confidenceTooltip: "mentioned in 1 source: Slack message",
      sourceRef: "slack-engineering-2026-04-27",
      why: "Team member reported blocker preventing task progress pending external vendor approval",
      evidence: "Nora in #engineering: 'Can't proceed with sensor install until vendor approves mounting specifications. Marking as blocked.'",
      interpretation: "AI detected status change indication from informal communication. Confidence is lower due to single informal source. Recommend clarification on vendor approval timeline.",
      currentBaseline: {
        status: "In Progress",
        dueDate: "May 01, 2026",
        owner: "Nora Koh",
      },
      proposedUpdate: {
        status: "Blocked",
        dueDate: "May 01, 2026",
        owner: "Nora Koh",
        downstreamImpact: "5 downstream sensor tasks may be delayed if not resolved within 3 days",
      },
      impact: {
        affectedTasks: ["SCI-092", "SCI-095", "SCI-098", "SCI-101", "SCI-104"],
        projectDelay: "7 days",
      },
    },
  ];

  const approvedApprovals = [
    {
      ...pendingApprovals[0],
      id: "APP-004",
      approvalDate: "Apr 26, 2026",
      approvedBy: "Sarah Johnson",
      approvalNote: "Approved with condition: vendor must commit to new delivery date",
      hadClarification: true,
    },
  ];

  const rejectedApprovals = [
    {
      ...pendingApprovals[1],
      id: "APP-005",
      rejectionDate: "Apr 25, 2026",
      rejectedBy: "Michael Lee",
      rejectionReason: "Insufficient evidence. Need confirmation from project lead before reassignment.",
      hadClarification: true,
    },
  ];

  const currentApprovals =
    filter === "pending"
      ? pendingApprovals
      : filter === "approved"
      ? approvedApprovals
      : rejectedApprovals;

  const sourceDocs = [
    {
      type: "Email",
      title: "RE: Steel Delivery Schedule Update",
      sender: "contractor@steelworks.com",
      date: "Apr 27, 2026 14:30",
      content: `Dear Project Team,

We regret to inform you that the steel delivery has been delayed by our supplier. The original delivery date of April 28 is no longer feasible.

We are requesting a 1-week extension for the foundation work completion. Our revised target is May 5, 2026.

We apologize for any inconvenience this may cause and will keep you updated on the delivery status.

Best regards,
Steel Works Procurement Team`,
      highlightText: "We are requesting a 1-week extension for the foundation work completion",
    },
    {
      type: "Meeting Notes",
      title: "Team Standup - M-088",
      sender: "Sarah Johnson",
      date: "Apr 27, 2026 10:00",
      content: `Meeting: Team Standup M-088
Date: April 27, 2026 10:00 AM
Attendees: Sarah Johnson, Jane Tan, Robert Kim

Discussion on contractor communication regarding steel delivery delay. Team consensus to approve extension pending PM review.

Action: Sarah to review contractor request and make approval decision.`,
      highlightText: "Team consensus to approve extension pending PM review",
    },
  ];

  const clarificationHistory = [
    {
      role: "assistant",
      content: "I detected a due date change request from the contractor. Should I proceed with creating an approval?",
      timestamp: "Apr 27, 10:35 AM",
    },
    {
      role: "user",
      content: "What's the reason for the delay?",
      timestamp: "Apr 27, 10:36 AM",
    },
    {
      role: "assistant",
      content: "The contractor cited a steel delivery delay from their supplier. The original date was April 28, and they're requesting an extension to May 5 (1 week delay).",
      timestamp: "Apr 27, 10:36 AM",
    },
    {
      role: "user",
      content: "Yes, create the approval for review.",
      timestamp: "Apr 27, 10:37 AM",
    },
  ];

  const handleSendClarification = () => {
    if (!clarificationInput.trim()) return;

    const userMessage = {
      role: "user",
      content: clarificationInput,
      timestamp: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
    };

    setClarificationMessages([...clarificationMessages, userMessage]);
    setClarificationInput("");

    setTimeout(() => {
      const aiResponse = {
        role: "assistant",
        content: "Thank you for the clarification. I'll update the approval request accordingly.",
        timestamp: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
      };
      setClarificationMessages((prev) => [...prev, aiResponse]);
    }, 1000);
  };

  const openRightPanel = (cardId: string, panelType: "source" | "clarification" | "history") => {
    setSelectedCard(cardId);
    setRightPanelType(panelType);
  };

  const closeRightPanel = () => {
    setSelectedCard(null);
  };

  return (
    <div className="h-full overflow-auto p-8 relative">
      <div>
        <div className="mb-8">
          <h1 className="text-slate-900 mb-1">Approval Queue</h1>
          <p className="text-slate-600">Review AI-detected changes and confirm accuracy</p>
        </div>

      <div className="flex gap-2 mb-6">
        <button
          onClick={() => setFilter("pending")}
          className={`px-4 py-2 rounded-lg transition-colors ${
            filter === "pending"
              ? "bg-amber-100 text-amber-800 border border-amber-200"
              : "bg-white border border-slate-200 text-slate-700 hover:bg-slate-50"
          }`}
        >
          Pending ({pendingApprovals.length})
        </button>
        <button
          onClick={() => setFilter("approved")}
          className={`px-4 py-2 rounded-lg transition-colors ${
            filter === "approved"
              ? "bg-green-100 text-green-800 border border-green-200"
              : "bg-white border border-slate-200 text-slate-700 hover:bg-slate-50"
          }`}
        >
          Approved ({approvedApprovals.length})
        </button>
        <button
          onClick={() => setFilter("rejected")}
          className={`px-4 py-2 rounded-lg transition-colors ${
            filter === "rejected"
              ? "bg-red-100 text-red-800 border border-red-200"
              : "bg-white border border-slate-200 text-slate-700 hover:bg-slate-50"
          }`}
        >
          Rejected ({rejectedApprovals.length})
        </button>
      </div>

      <div className="space-y-6">
        {currentApprovals.map((approval) => (
          <div key={approval.id} className="bg-white rounded-lg border border-slate-200 shadow-sm overflow-hidden">
            <div className="bg-slate-50 px-6 py-4 border-b border-slate-200">
              <div className="flex items-center justify-between">
                <div>
                  <h3 className="text-slate-900 mb-1">{approval.taskTitle}</h3>
                  <div className="text-sm text-slate-600">
                    {approval.taskId} • {approval.projectId}
                  </div>
                </div>
                <button
                  onClick={() => setShowSimulateImpact(showSimulateImpact === approval.id ? null : approval.id)}
                  className={`flex items-center gap-2 px-3 py-2 rounded-lg text-sm transition-colors ${
                    filter === "pending"
                      ? showSimulateImpact === approval.id
                        ? "border border-[#14B8A6] bg-[#14B8A6] text-white"
                        : "border border-slate-200 text-slate-700 hover:bg-white"
                      : "border border-slate-300 text-slate-400 cursor-not-allowed"
                  }`}
                  disabled={filter !== "pending"}
                >
                  <TrendingUp size={16} />
                  {showSimulateImpact === approval.id ? "Hide Simulation" : "Simulate Impact"}
                </button>
              </div>
            </div>

            <div className="p-6">
              <div className="flex items-center gap-4 mb-6 flex-wrap">
                <div className="text-sm text-slate-700">
                  <span className="text-slate-500">Change Type:</span> {approval.changeType}
                </div>
                <div className="text-sm">
                  <span className="text-slate-500">Risk:</span> {approval.riskEmoji}{" "}
                  <span
                    className={
                      approval.riskLevel === "HIGH"
                        ? "text-red-700"
                        : approval.riskLevel === "MEDIUM"
                        ? "text-amber-700"
                        : "text-blue-700"
                    }
                  >
                    {approval.riskLevel}
                  </span>{" "}
                  <span className="text-slate-600">- {approval.riskDescription}</span>
                </div>
                <div className="text-sm text-slate-700 flex items-center gap-1 group relative">
                  <span className="text-slate-500">Confidence:</span> {approval.confidence}
                  <Info size={14} className="text-slate-400 cursor-help" />
                  <div className="absolute bottom-full left-0 mb-2 hidden group-hover:block bg-slate-900 text-white text-xs rounded px-3 py-2 whitespace-nowrap z-10">
                    {approval.confidenceTooltip}
                  </div>
                </div>
                <div className="text-sm text-slate-700">
                  <span className="text-slate-500">Source:</span>{" "}
                  <button className="text-blue-600 hover:underline">{approval.sourceRef}</button>
                </div>
              </div>

              <div className="mb-6">
                <h4 className="text-sm text-slate-900 mb-3 flex items-center gap-2">
                  <Sparkles size={14} className="text-[#14B8A6]" />
                  AI Insight
                </h4>
                <div className="space-y-3">
                  <div>
                    <div className="text-xs text-slate-500 mb-1">WHY</div>
                    <div className="text-sm text-slate-700 bg-slate-50 rounded p-3">{approval.why}</div>
                  </div>
                  <div>
                    <div className="text-xs text-slate-500 mb-1">EVIDENCE</div>
                    <div className="text-sm text-slate-700 bg-blue-50 border-l-4 border-blue-400 rounded p-3 italic">
                      "{approval.evidence}"
                    </div>
                  </div>
                  <div>
                    <div className="text-xs text-slate-500 mb-1">INTERPRETATION</div>
                    <div className="text-sm text-slate-700 bg-slate-50 rounded p-3">
                      {approval.interpretation}
                    </div>
                  </div>
                </div>
              </div>

              <div className="mb-6">
                <h4 className="text-sm text-slate-900 mb-3">Comparison</h4>
                <div className="grid grid-cols-2 gap-4">
                  <div className="border border-slate-200 rounded-lg p-4 bg-red-50">
                    <div className="text-xs text-slate-500 mb-3">Current Baseline</div>
                    <div className="space-y-2">
                      <div>
                        <div className="text-xs text-slate-500">Status</div>
                        <div className="text-sm text-slate-900">{approval.currentBaseline.status}</div>
                      </div>
                      <div>
                        <div className="text-xs text-slate-500">Due Date</div>
                        <div className="text-sm text-slate-900">{approval.currentBaseline.dueDate}</div>
                      </div>
                      <div>
                        <div className="text-xs text-slate-500">Owner</div>
                        <div className="text-sm text-slate-900">{approval.currentBaseline.owner}</div>
                      </div>
                    </div>
                  </div>
                  <div className="border border-slate-200 rounded-lg p-4 bg-green-50">
                    <div className="text-xs text-slate-500 mb-3">Proposed Update</div>
                    <div className="space-y-2">
                      <div>
                        <div className="text-xs text-slate-500">Status</div>
                        <div className="text-sm text-slate-900">{approval.proposedUpdate.status}</div>
                      </div>
                      <div>
                        <div className="text-xs text-slate-500">Due Date</div>
                        <div className="text-sm text-slate-900">{approval.proposedUpdate.dueDate}</div>
                      </div>
                      <div>
                        <div className="text-xs text-slate-500">Owner</div>
                        <div className="text-sm text-slate-900">{approval.proposedUpdate.owner}</div>
                      </div>
                      <div>
                        <div className="text-xs text-slate-500">Downstream Impact</div>
                        <div className="text-sm text-slate-700">{approval.proposedUpdate.downstreamImpact}</div>
                      </div>
                    </div>
                  </div>
                </div>
              </div>

              <div className="mb-6 bg-amber-50 border border-amber-200 rounded-lg p-4">
                <h4 className="text-sm text-slate-900 mb-2">Impact Summary</h4>
                <div className="text-sm text-slate-700">
                  <div className="mb-1">
                    Affected Tasks: {approval.impact.affectedTasks.length > 0 ? approval.impact.affectedTasks.join(", ") : "None"}
                  </div>
                  <div>Estimated Project Delay: {approval.impact.projectDelay}</div>
                </div>
              </div>

              {filter === "pending" && (
                <div className="flex items-center gap-3">
                  <button
                    onClick={() => openRightPanel(approval.id, "source")}
                    className={`flex items-center gap-2 border px-4 py-2 rounded-lg transition-colors ${
                      selectedCard === approval.id && rightPanelType === "source"
                        ? "border-[#14B8A6] bg-[#14B8A6] text-white"
                        : "border-slate-200 text-slate-700 hover:bg-slate-50"
                    }`}
                  >
                    <ExternalLink size={16} />
                    View Source
                  </button>
                  <button
                    onClick={() => openRightPanel(approval.id, "clarification")}
                    className={`flex items-center gap-2 border px-4 py-2 rounded-lg transition-colors ${
                      selectedCard === approval.id && rightPanelType === "clarification"
                        ? "border-[#14B8A6] bg-[#14B8A6] text-white"
                        : "border-slate-200 text-slate-700 hover:bg-slate-50"
                    }`}
                  >
                    <MessageCircle size={16} />
                    Ask for Clarification
                  </button>
                  <button className="flex items-center gap-2 bg-green-600 text-white px-4 py-2 rounded-lg hover:bg-green-700 transition-colors">
                    <Check size={16} />
                    Approve
                  </button>
                  <button
                    onClick={() => setShowRejectReason(approval.id)}
                    className="flex items-center gap-2 bg-red-600 text-white px-4 py-2 rounded-lg hover:bg-red-700 transition-colors"
                  >
                    <X size={16} />
                    Reject
                  </button>
                </div>
              )}

              {showRejectReason === approval.id && (
                <div className="mt-4 p-4 bg-slate-50 rounded-lg border border-slate-200">
                  <label className="text-sm text-slate-700 mb-2 block">Rejection Reason</label>
                  <textarea
                    className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-red-500 text-sm"
                    rows={3}
                    placeholder="Enter reason for rejection..."
                  />
                  <div className="flex gap-2 mt-3">
                    <button
                      onClick={() => setShowRejectReason(null)}
                      className="px-4 py-2 border border-slate-200 rounded-lg text-slate-700 hover:bg-white text-sm"
                    >
                      Cancel
                    </button>
                    <button
                      onClick={() => {
                        setShowRejectReason(null);
                        alert("Approval rejected");
                      }}
                      className="px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 text-sm"
                    >
                      Confirm Rejection
                    </button>
                  </div>
                </div>
              )}

              {filter === "approved" && "approvalDate" in approval && (
                <div>
                  <div className="flex items-center gap-3 mb-4">
                    <button
                      onClick={() => openRightPanel(approval.id, "source")}
                      className={`flex items-center gap-2 border px-4 py-2 rounded-lg transition-colors ${
                        selectedCard === approval.id && rightPanelType === "source"
                          ? "border-[#14B8A6] bg-[#14B8A6] text-white"
                          : "border-slate-200 text-slate-700 hover:bg-slate-50"
                      }`}
                    >
                      <ExternalLink size={16} />
                      View Source
                    </button>
                    {approval.hadClarification && (
                      <button
                        onClick={() => openRightPanel(approval.id, "history")}
                        className={`flex items-center gap-2 border px-4 py-2 rounded-lg transition-colors ${
                          selectedCard === approval.id && rightPanelType === "history"
                            ? "border-[#14B8A6] bg-[#14B8A6] text-white"
                            : "border-slate-200 text-slate-700 hover:bg-slate-50"
                        }`}
                      >
                        <MessageCircle size={16} />
                        Show Clarification History
                      </button>
                    )}
                  </div>

                  <div className="mb-4">
                    <div className="text-xs text-slate-500 mb-2">COMMITTED SCHEDULE</div>
                    <GanttChart
                      tasks={projectTasks.map((task) => ({
                        ...task,
                        status: task.id === "AEP-445" ? "on-track" as const : task.status,
                        endDate: task.id === "AEP-445" ? new Date(2026, 4, 5) : task.endDate,
                      }))}
                      showCriticalPath={false}
                      showDependencies={false}
                      showTodayLine={true}
                      compact={true}
                    />
                  </div>

                  <div className="bg-green-50 border border-green-200 rounded-lg p-4">
                    <div className="flex items-start gap-2">
                      <span className="text-green-600">✅</span>
                      <div className="flex-1">
                        <div className="text-sm text-green-900 mb-1">
                          Approved on {approval.approvalDate} by {approval.approvedBy}
                        </div>
                        {approval.approvalNote && (
                          <div className="text-sm text-green-700">Note: {approval.approvalNote}</div>
                        )}
                      </div>
                    </div>
                  </div>
                </div>
              )}

              {filter === "rejected" && "rejectionDate" in approval && (
                <div>
                  <div className="flex items-center gap-3 mb-4">
                    <button
                      onClick={() => openRightPanel(approval.id, "source")}
                      className={`flex items-center gap-2 border px-4 py-2 rounded-lg transition-colors ${
                        selectedCard === approval.id && rightPanelType === "source"
                          ? "border-[#14B8A6] bg-[#14B8A6] text-white"
                          : "border-slate-200 text-slate-700 hover:bg-slate-50"
                      }`}
                    >
                      <ExternalLink size={16} />
                      View Source
                    </button>
                    <button
                      onClick={() => openRightPanel(approval.id, "history")}
                      className={`flex items-center gap-2 border px-4 py-2 rounded-lg transition-colors ${
                        selectedCard === approval.id && rightPanelType === "history"
                            ? "border-[#14B8A6] bg-[#14B8A6] text-white"
                            : "border-slate-200 text-slate-700 hover:bg-slate-50"
                      }`}
                    >
                      <MessageCircle size={16} />
                      Show Clarification History
                    </button>
                  </div>

                  <div className="mb-4">
                    <div className="text-xs text-slate-500 mb-2">REJECTED PROPOSAL</div>
                    <div className="opacity-40 grayscale">
                      <GanttChart
                        tasks={projectTasks}
                        showCriticalPath={false}
                        showDependencies={false}
                        showTodayLine={true}
                        compact={true}
                        proposedChanges={{
                          taskId: "MBI-223",
                          newEndDate: new Date(2026, 4, 10),
                          affectedTasks: [],
                        }}
                      />
                    </div>
                  </div>

                  <div className="bg-red-50 border border-red-200 rounded-lg p-4">
                    <div className="flex items-start gap-2">
                      <span className="text-red-600">❌</span>
                      <div className="flex-1">
                        <div className="text-sm text-red-900 mb-1">
                          Rejected on {approval.rejectionDate} by {approval.rejectedBy}
                        </div>
                        <div className="text-sm text-red-700">Reason: {approval.rejectionReason}</div>
                      </div>
                    </div>
                  </div>
                </div>
              )}
            </div>
          </div>
        ))}
      </div>

      {selectedCard && rightPanelType === "source" && (
        <>
          <div
            className="fixed inset-0 bg-black/20 z-40"
            onClick={closeRightPanel}
          />
          <div className="fixed top-0 right-0 h-full w-96 bg-white border-l border-slate-200 shadow-2xl flex flex-col z-50 animate-slide-in">
          <div className="border-b border-slate-200 px-6 py-4 flex items-center justify-between bg-slate-50">
            <h3 className="text-slate-900">Source Documents</h3>
            <button
              onClick={closeRightPanel}
              className="text-slate-400 hover:text-slate-600"
            >
              <X size={20} />
            </button>
          </div>
          <div className="flex-1 overflow-auto p-6 space-y-6">
            {sourceDocs.map((doc, idx) => (
              <div key={idx} className="border border-slate-200 rounded-lg overflow-hidden">
                <div className="bg-slate-50 px-4 py-3 border-b border-slate-200">
                  <div className="flex items-center gap-2 mb-1">
                    <FileText size={14} className="text-slate-500" />
                    <span className="text-xs text-slate-500">{doc.type}</span>
                  </div>
                  <div className="text-sm text-slate-900 mb-1">{doc.title}</div>
                  <div className="text-xs text-slate-500">
                    {doc.sender} • {doc.date}
                  </div>
                </div>
                <div className="p-4">
                  <div className="text-sm text-slate-700 whitespace-pre-line leading-relaxed">
                    {doc.content.split(doc.highlightText).map((part, i, arr) => (
                      <span key={i}>
                        {part}
                        {i < arr.length - 1 && (
                          <span className="bg-yellow-200 px-1 rounded">{doc.highlightText}</span>
                        )}
                      </span>
                    ))}
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
        </>
      )}

      {selectedCard && rightPanelType === "clarification" && (
        <>
          <div
            className="fixed inset-0 bg-black/20 z-40"
            onClick={closeRightPanel}
          />
          <div className="fixed top-0 right-0 h-full w-96 bg-white border-l border-slate-200 shadow-2xl flex flex-col z-50 animate-slide-in">
          <div className="border-b border-slate-200 px-6 py-4 flex items-center justify-between bg-slate-50">
            <h3 className="text-slate-900">Ask for Clarification</h3>
            <button
              onClick={closeRightPanel}
              className="text-slate-400 hover:text-slate-600"
            >
              <X size={20} />
            </button>
          </div>
          <div className="flex-1 overflow-auto p-6 space-y-4">
            {clarificationMessages.map((message, idx) => (
              <div
                key={idx}
                className={`flex gap-3 ${message.role === "user" ? "flex-row-reverse" : ""}`}
              >
                <div
                  className={`w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0 ${
                    message.role === "assistant" ? "bg-blue-100" : "bg-slate-200"
                  }`}
                >
                  {message.role === "assistant" ? (
                    <Bot size={16} className="text-blue-600" />
                  ) : (
                    <User size={16} className="text-slate-600" />
                  )}
                </div>
                <div className={`flex-1 ${message.role === "user" ? "flex justify-end" : ""}`}>
                  <div
                    className={`rounded-lg p-3 ${
                      message.role === "assistant"
                        ? "bg-slate-50 border border-slate-200"
                        : "bg-blue-600 text-white"
                    }`}
                  >
                    <p className="text-sm">{message.content}</p>
                    <div
                      className={`text-xs mt-2 ${
                        message.role === "assistant" ? "text-slate-500" : "text-blue-100"
                      }`}
                    >
                      {message.timestamp}
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
          <div className="border-t border-slate-200 p-4">
            <div className="flex gap-2">
              <input
                type="text"
                value={clarificationInput}
                onChange={(e) => setClarificationInput(e.target.value)}
                onKeyPress={(e) => e.key === "Enter" && handleSendClarification()}
                placeholder="Type your question..."
                className="flex-1 px-4 py-2 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#14B8A6] text-sm"
              />
              <button
                onClick={handleSendClarification}
                className="px-4 py-2 bg-[#14B8A6] text-white rounded-lg hover:bg-[#0F9488] transition-colors"
              >
                <Send size={16} />
              </button>
            </div>
          </div>
        </div>
        </>
      )}

      {selectedCard && rightPanelType === "history" && (
        <>
          <div
            className="fixed inset-0 bg-black/20 z-40"
            onClick={closeRightPanel}
          />
          <div className="fixed top-0 right-0 h-full w-96 bg-white border-l border-slate-200 shadow-2xl flex flex-col z-50 animate-slide-in">
          <div className="border-b border-slate-200 px-6 py-4 flex items-center justify-between bg-slate-50">
            <h3 className="text-slate-900">Clarification History</h3>
            <button
              onClick={closeRightPanel}
              className="text-slate-400 hover:text-slate-600"
            >
              <X size={20} />
            </button>
          </div>
          <div className="flex-1 overflow-auto p-6 space-y-4">
            {clarificationHistory.map((message, idx) => (
              <div
                key={idx}
                className={`flex gap-3 ${message.role === "user" ? "flex-row-reverse" : ""}`}
              >
                <div
                  className={`w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0 ${
                    message.role === "assistant" ? "bg-blue-100" : "bg-slate-200"
                  }`}
                >
                  {message.role === "assistant" ? (
                    <Bot size={16} className="text-blue-600" />
                  ) : (
                    <User size={16} className="text-slate-600" />
                  )}
                </div>
                <div className={`flex-1 ${message.role === "user" ? "flex justify-end" : ""}`}>
                  <div
                    className={`rounded-lg p-3 ${
                      message.role === "assistant"
                        ? "bg-slate-50 border border-slate-200"
                        : "bg-blue-600 text-white"
                    }`}
                  >
                    <p className="text-sm">{message.content}</p>
                    <div
                      className={`text-xs mt-2 ${
                        message.role === "assistant" ? "text-slate-500" : "text-blue-100"
                      }`}
                    >
                      {message.timestamp}
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
          <div className="border-t border-slate-200 p-4 bg-slate-50">
            <div className="flex items-center justify-center gap-2 text-sm text-slate-500">
              <MessageCircle size={16} />
              <span>Conversation archived - No longer active</span>
            </div>
          </div>
        </div>
        </>
      )}

      </div>

      {showSimulateImpact && (
        <div className="fixed bottom-0 left-0 right-0 bg-white border-t-2 border-slate-200 shadow-2xl p-6 z-50" style={{ height: "500px" }}>
          <div className="flex items-center justify-between mb-4">
            <div>
              <h3 className="text-slate-900">Gantt Chart Impact Simulation</h3>
              <p className="text-sm text-slate-600 mt-1">
                Orange dashed bar shows proposed change • Affected tasks marked with warning icon
              </p>
            </div>
            <button
              onClick={() => setShowSimulateImpact(null)}
              className="text-slate-400 hover:text-slate-600"
            >
              <X size={20} />
            </button>
          </div>
          <div className="overflow-auto" style={{ height: "calc(100% - 60px)" }}>
            <GanttChart
              tasks={projectTasks}
              showCriticalPath={true}
              showDependencies={true}
              showTodayLine={true}
              proposedChanges={{
                taskId: "AEP-445",
                newEndDate: new Date(2026, 4, 5),
                affectedTasks: ["AEP-450", "AEP-467", "AEP-482"],
              }}
            />
          </div>
        </div>
      )}
    </div>
  );
}
