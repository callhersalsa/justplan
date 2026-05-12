import { useState } from "react";
import { Plus, Mail, MessageSquare, FileText, X, Search } from "lucide-react";

export function DataSources() {
  const [activeFilter, setActiveFilter] = useState<"emails" | "chats" | "meetings">("emails");
  const [selectedSource, setSelectedSource] = useState<string | null>(null);
  const [showAddModal, setShowAddModal] = useState(false);
  const [modalTab, setModalTab] = useState<"emails" | "chats" | "meetings">("emails");
  const [uploadMethod, setUploadMethod] = useState<"manual">("manual");
  const [emailFilter, setEmailFilter] = useState("");
  const [chatFilter, setChatFilter] = useState("");
  const [meetingFilter, setMeetingFilter] = useState("");

  const emails = [
    {
      id: "email-001",
      sender: "contractor@steelworks.com",
      timestamp: "Apr 27, 2026 14:30",
      subject: "RE: Steel Delivery Schedule Update",
      preview: "We regret to inform you that the steel delivery has been delayed by our supplier...",
      changesExtracted: 1,
      fullContent: `Dear Project Team,

We regret to inform you that the steel delivery has been delayed by our supplier. The original delivery date of April 28 is no longer feasible.

We are requesting a 1-week extension for the foundation work completion. Our revised target is May 5, 2026.

We apologize for any inconvenience this may cause and will keep you updated on the delivery status.

Best regards,
Steel Works Procurement Team`,
    },
    {
      id: "email-002",
      sender: "vendor@iotsensors.com",
      timestamp: "Apr 27, 2026 09:15",
      subject: "Mounting Specification Approval Required",
      preview: "Before we can proceed with sensor installation in Zone 4, we need approval...",
      changesExtracted: 1,
      fullContent: `Hi Nora,

Before we can proceed with sensor installation in Zone 4, we need approval of the mounting specifications we submitted last week.

The installation is currently on hold pending your team's review and approval.

Please advise on timeline so we can plan our installation schedule accordingly.

Thanks,
IoT Sensors Support`,
    },
  ];

  const chats = [
    {
      id: "chat-001",
      sender: "Nora Koh",
      timestamp: "Apr 27, 2026 11:45",
      subject: "#engineering channel",
      preview: "Can't proceed with sensor install until vendor approves mounting specs...",
      changesExtracted: 1,
      fullContent: `[11:45 AM] Nora Koh
Can't proceed with sensor install until vendor approves mounting specifications. Marking SCI-089 as blocked.

[11:47 AM] Michael Lee
Thanks for the update Nora. Do we have an ETA on the approval?

[11:48 AM] Nora Koh
Vendor said they need 2-3 business days. I'll follow up tomorrow.`,
    },
  ];

  const meetings = [
    {
      id: "meeting-001",
      sender: "Sarah Johnson",
      timestamp: "Apr 27, 2026 10:00",
      subject: "Team Standup - M-090",
      preview: "Discussed resource allocation and workload distribution across projects...",
      changesExtracted: 3,
      fullContent: `Meeting: Team Standup M-090
Date: April 27, 2026 10:00 AM
Attendees: Sarah Johnson, Jane Tan, Robert Kim, Michael Lee

Agenda Items:

1. Resource Allocation
- Robert overloaded with AEP tasks (currently 12 active)
- Jane has capacity (8 active tasks)
- Decision: Jane to take over MBI-223 structural review

2. Project Status Updates
- MBI-2026: On track, 92% complete
- AEP-2026: At risk due to steel delivery delay
- RNU-2026: Progressing smoothly

3. Action Items
- Jane: Begin work on MBI-223 by end of week
- Robert: Focus on AEP critical path tasks
- Sarah: Follow up with contractor on steel delivery

Meeting adjourned at 10:45 AM`,
    },
  ];

  const allSources = {
    emails,
    chats,
    meetings,
  };

  const currentSources = allSources[activeFilter];
  const selectedSourceData = currentSources.find((s) => s.id === selectedSource);

  return (
    <div className="p-8 h-[calc(100vh-4rem)] flex flex-col">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-slate-900 mb-1">Data Sources</h1>
          <p className="text-slate-600">Manage incoming communications and document extractions</p>
        </div>
        <button
          onClick={() => setShowAddModal(true)}
          className="flex items-center gap-2 bg-[#14B8A6] text-white px-4 py-2 rounded-lg hover:bg-[#0F9488] transition-colors"
        >
          <Plus size={16} />
          Add Source
        </button>
      </div>

      <div className="flex gap-2 mb-6">
        <button
          onClick={() => setActiveFilter("emails")}
          className={`flex items-center gap-2 px-4 py-2 rounded-lg transition-colors ${
            activeFilter === "emails"
              ? "bg-[#14B8A6] text-white"
              : "bg-white border border-slate-200 text-slate-700 hover:bg-slate-50"
          }`}
        >
          <Mail size={16} />
          Emails ({emails.length})
        </button>
        <button
          onClick={() => setActiveFilter("chats")}
          className={`flex items-center gap-2 px-4 py-2 rounded-lg transition-colors ${
            activeFilter === "chats"
              ? "bg-[#14B8A6] text-white"
              : "bg-white border border-slate-200 text-slate-700 hover:bg-slate-50"
          }`}
        >
          <MessageSquare size={16} />
          Chats ({chats.length})
        </button>
        <button
          onClick={() => setActiveFilter("meetings")}
          className={`flex items-center gap-2 px-4 py-2 rounded-lg transition-colors ${
            activeFilter === "meetings"
              ? "bg-[#14B8A6] text-white"
              : "bg-white border border-slate-200 text-slate-700 hover:bg-slate-50"
          }`}
        >
          <FileText size={16} />
          Meeting Notes ({meetings.length})
        </button>
      </div>

      <div className="flex-1 flex gap-6 overflow-hidden">
        <div className="flex-1 bg-white rounded-lg border border-slate-200 shadow-sm overflow-hidden" style={{ width: "66.666%" }}>
          <div className="border-b border-slate-200 bg-slate-50 px-6 py-4">
            <div className="flex items-center justify-between mb-3">
              <h3 className="text-slate-900">Inbox</h3>
            </div>
            <div className="relative">
              <Search size={16} className="absolute left-3 top-1/2 transform -translate-y-1/2 text-slate-400" />
              <input
                type="text"
                placeholder={`Search ${activeFilter}...`}
                value={activeFilter === "emails" ? emailFilter : activeFilter === "chats" ? chatFilter : meetingFilter}
                onChange={(e) => {
                  if (activeFilter === "emails") setEmailFilter(e.target.value);
                  else if (activeFilter === "chats") setChatFilter(e.target.value);
                  else setMeetingFilter(e.target.value);
                }}
                className="w-full pl-10 pr-4 py-2 border border-slate-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-[#14B8A6]"
              />
            </div>
          </div>
          <div className="divide-y divide-slate-100 overflow-auto" style={{ maxHeight: "calc(100vh - 20rem)" }}>
            {currentSources
              .filter((source) => {
                const searchTerm = activeFilter === "emails" ? emailFilter : activeFilter === "chats" ? chatFilter : meetingFilter;
                if (!searchTerm) return true;
                return (
                  source.sender.toLowerCase().includes(searchTerm.toLowerCase()) ||
                  source.subject.toLowerCase().includes(searchTerm.toLowerCase()) ||
                  source.preview.toLowerCase().includes(searchTerm.toLowerCase())
                );
              })
              .map((source) => (
                <div
                  key={source.id}
                  onClick={() => setSelectedSource(source.id)}
                  className={`p-4 cursor-pointer transition-colors ${
                    selectedSource === source.id ? "bg-blue-50" : "hover:bg-slate-50"
                  }`}
                >
                  <div className="flex items-start justify-between mb-2">
                    <div className="flex-1">
                      <div className="text-sm text-slate-900 mb-1">{source.sender}</div>
                      <div className="text-xs text-slate-500">{source.timestamp}</div>
                    </div>
                  </div>
                  <div className="text-sm text-slate-700 mb-2">{source.subject}</div>
                  <div className="text-sm text-slate-600 mb-3">{source.preview}</div>
                  <div className="text-xs bg-blue-50 text-blue-700 px-2 py-1 rounded inline-block">
                    {source.changesExtracted} Change{source.changesExtracted !== 1 ? "s" : ""} Extracted
                  </div>
                </div>
              ))}
          </div>
        </div>

        <div className="bg-white rounded-lg border border-slate-200 shadow-sm p-6 overflow-auto" style={{ width: "33.333%" }}>
          {selectedSourceData ? (
            <div>
              <div className="border-b border-slate-200 pb-4 mb-4">
                <div className="text-sm text-slate-500 mb-1">{selectedSourceData.timestamp}</div>
                <h3 className="text-slate-900 mb-2">{selectedSourceData.subject}</h3>
                <div className="text-sm text-slate-600">From: {selectedSourceData.sender}</div>
              </div>
              <div className="text-sm text-slate-700 whitespace-pre-line leading-relaxed">
                {selectedSourceData.fullContent}
              </div>
            </div>
          ) : (
            <div className="flex items-center justify-center h-full text-slate-400">
              <div className="text-center">
                <FileText size={48} className="mx-auto mb-4 opacity-50" />
                <p>Select a source to view content</p>
              </div>
            </div>
          )}
        </div>
      </div>

      {showAddModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 w-full max-w-2xl max-h-[90vh] overflow-auto">
            <div className="flex items-center justify-between mb-6">
              <h3 className="text-slate-900">Add New Source</h3>
              <button
                onClick={() => setShowAddModal(false)}
                className="text-slate-400 hover:text-slate-600"
              >
                <X size={20} />
              </button>
            </div>

            <div className="flex gap-2 mb-6">
              <button
                onClick={() => setModalTab("emails")}
                className={`flex-1 py-2 rounded-lg transition-colors ${
                  modalTab === "emails"
                    ? "bg-[#14B8A6] text-white"
                    : "bg-slate-100 text-slate-700 hover:bg-slate-200"
                }`}
              >
                Emails
              </button>
              <button
                onClick={() => setModalTab("chats")}
                className={`flex-1 py-2 rounded-lg transition-colors ${
                  modalTab === "chats"
                    ? "bg-[#14B8A6] text-white"
                    : "bg-slate-100 text-slate-700 hover:bg-slate-200"
                }`}
              >
                Chats
              </button>
              <button
                onClick={() => setModalTab("meetings")}
                className={`flex-1 py-2 rounded-lg transition-colors ${
                  modalTab === "meetings"
                    ? "bg-[#14B8A6] text-white"
                    : "bg-slate-100 text-slate-700 hover:bg-slate-200"
                }`}
              >
                Meeting Notes
              </button>
            </div>

            <div className="space-y-4">
              <div>
                <label className="text-sm text-slate-700 mb-1 block">Project ID</label>
                <select className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#14B8A6]">
                  <option>MBI-2026 - Marina Bay Infrastructure</option>
                  <option>AEP-2026 - Airport Expansion Phase 3</option>
                  <option>RNU-2026 - Rail Network Upgrade</option>
                  <option>SCI-2026 - Smart City IoT Rollout</option>
                </select>
              </div>

              {modalTab === "meetings" && (
                <>
                  <div>
                    <label className="text-sm text-slate-700 mb-1 block">Meeting DateTime</label>
                    <input
                      type="datetime-local"
                      className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#14B8A6]"
                    />
                  </div>
                  <div>
                    <label className="text-sm text-slate-700 mb-1 block">Project Title</label>
                    <input
                      type="text"
                      className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#14B8A6]"
                      placeholder="Enter meeting title"
                    />
                  </div>
                  <div>
                    <label className="text-sm text-slate-700 mb-1 block">Attendees</label>
                    <input
                      type="text"
                      className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#14B8A6]"
                      placeholder="Comma-separated list of attendees"
                    />
                  </div>
                  <div>
                    <label className="text-sm text-slate-700 mb-1 block">Notes Text</label>
                    <textarea
                      className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#14B8A6]"
                      rows={6}
                      placeholder="Paste meeting notes here..."
                    />
                  </div>
                </>
              )}

              {modalTab === "chats" && (
                <>
                  <div>
                    <label className="text-sm text-slate-700 mb-1 block">Channel</label>
                    <input
                      type="text"
                      className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#14B8A6]"
                      placeholder="e.g., #engineering"
                    />
                  </div>
                  <div>
                    <label className="text-sm text-slate-700 mb-1 block">Timestamp</label>
                    <input
                      type="datetime-local"
                      className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#14B8A6]"
                    />
                  </div>
                  <div>
                    <label className="text-sm text-slate-700 mb-1 block">Sender</label>
                    <input
                      type="text"
                      className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#14B8A6]"
                      placeholder="Enter sender name"
                    />
                  </div>
                  <div>
                    <label className="text-sm text-slate-700 mb-1 block">Message Type</label>
                    <select className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#14B8A6]">
                      <option>Direct Message</option>
                      <option>Channel Message</option>
                      <option>Thread Reply</option>
                    </select>
                  </div>
                  <div>
                    <label className="text-sm text-slate-700 mb-1 block">Message</label>
                    <textarea
                      className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#14B8A6]"
                      rows={4}
                      placeholder="Enter message content..."
                    />
                  </div>
                  <div>
                    <label className="text-sm text-slate-700 mb-1 block">Reply-to ID (optional)</label>
                    <input
                      type="text"
                      className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#14B8A6]"
                      placeholder="Enter message ID if this is a reply"
                    />
                  </div>
                </>
              )}

              {modalTab === "emails" && (
                <>
                  <div>
                    <label className="text-sm text-slate-700 mb-1 block">Sent DateTime</label>
                    <input
                      type="datetime-local"
                      className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#14B8A6]"
                    />
                  </div>
                  <div>
                    <label className="text-sm text-slate-700 mb-1 block">From</label>
                    <input
                      type="email"
                      className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#14B8A6]"
                      placeholder="sender@example.com"
                    />
                  </div>
                  <div>
                    <label className="text-sm text-slate-700 mb-1 block">To</label>
                    <input
                      type="email"
                      className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#14B8A6]"
                      placeholder="recipient@example.com"
                    />
                  </div>
                  <div>
                    <label className="text-sm text-slate-700 mb-1 block">Subject</label>
                    <input
                      type="text"
                      className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#14B8A6]"
                      placeholder="Enter email subject"
                    />
                  </div>
                  <div>
                    <label className="text-sm text-slate-700 mb-1 block">Body</label>
                    <textarea
                      className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#14B8A6]"
                      rows={6}
                      placeholder="Enter email body..."
                    />
                  </div>
                </>
              )}
            </div>

            <div className="flex gap-3 mt-6">
              <button
                onClick={() => setShowAddModal(false)}
                className="flex-1 px-4 py-2 border border-slate-200 rounded-lg text-slate-700 hover:bg-slate-50"
              >
                Cancel
              </button>
              <button
                onClick={() => {
                  setShowAddModal(false);
                  alert("Source added successfully");
                }}
                className="flex-1 px-4 py-2 bg-[#14B8A6] text-white rounded-lg hover:bg-[#0F9488]"
              >
                Add Source
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}