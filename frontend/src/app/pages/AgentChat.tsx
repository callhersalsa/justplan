import { useState } from "react";
import { Send, Paperclip, Bot, User, Sparkles, FileText } from "lucide-react";

export function AgentChat() {
  const [activeTab, setActiveTab] = useState<"chat" | "clarification">("chat");
  const [input, setInput] = useState("");
  const [selectedClarification, setSelectedClarification] = useState<string | null>(null);
  const [messages, setMessages] = useState([
    {
      role: "assistant",
      content: "Hello! I'm your AI project assistant. I can help you:\n\n• Extract tasks and action items from meeting notes\n• Parse emails for deadline changes\n• Answer questions about project status\n• Suggest risk mitigation strategies\n\nHow can I assist you today?",
      timestamp: "10:30 AM",
    },
  ]);

  const clarifications = [
    {
      id: "CLR-001",
      title: "Missing Owner for HVAC Task",
      urgency: "High",
      source: "Email from contractor (Apr 27)",
      snippet: "We need someone to review the HVAC specifications before we can proceed with the installation.",
      question: "Who should be assigned as the owner for Task #MBI-334 (HVAC specification review)?",
    },
    {
      id: "CLR-002",
      title: "Ambiguous Date in Meeting M-088",
      urgency: "Medium",
      source: "Meeting notes M-088 (Apr 25)",
      snippet: "Foundation work must be completed by end of next month to avoid delays.",
      question: "Does 'end of next month' refer to May 31 or June 30, 2026?",
    },
    {
      id: "CLR-003",
      title: "Unclear Budget Allocation",
      urgency: "Low",
      source: "Email thread RE: Q2 Budget",
      snippet: "The additional $2M should be allocated to either the airport or rail project.",
      question: "Should the $2M budget increase be allocated to AEP-2026 or RNU-2026?",
    },
  ];

  const recentExtractions = [
    { type: "Task Change", content: "Due date extension for Task #AEP-445", source: "Contractor email", time: "1h ago" },
    { type: "New Task", content: "3 action items from standup", source: "Meeting M-090", time: "3h ago" },
    { type: "Risk Alert", content: "Supply chain delay identified", source: "Vendor email", time: "5h ago" },
  ];

  const detectedMentions = [
    { type: "Person", name: "Jane Tan" },
    { type: "Project", name: "MBI-2026" },
    { type: "Document", name: "Email-Apr27-Contractor" },
  ];

  const handleSend = async () => {
    if (!input.trim()) return;

    const userMessage = {
      role: "user",
      content: input,
      timestamp: new Date().toLocaleTimeString([], {
        hour: "2-digit",
        minute: "2-digit",
      }),
    };

    setMessages((prev) => [...prev, userMessage]);

    const currentInput = input;
    setInput("");

    try {
      const response = await fetch(
        `${(import.meta as any).env.VITE_API_URL}/chatbot/chat`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            message: currentInput,
            project_id: null,
            session_id: null,
          }),
        }
      );

      if (!response.ok) {
        throw new Error("Failed to contact backend");
      }

      const data = await response.json();

      const aiResponse = {
        role: "assistant",
        content: data.content,
        timestamp: new Date().toLocaleTimeString([], {
          hour: "2-digit",
          minute: "2-digit",
        }),
      };

      setMessages((prev) => [...prev, aiResponse]);

    } catch (error) {
      console.error(error);

      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: "Failed to connect to backend API.",
          timestamp: new Date().toLocaleTimeString([], {
            hour: "2-digit",
            minute: "2-digit",
          }),
        },
      ]);
    }
  };

  const selectedClarificationData = clarifications.find((c) => c.id === selectedClarification);

  return (
    <div className="p-8 h-[calc(100vh-4rem)] flex flex-col">
      <div className="mb-6">
        <h1 className="text-slate-900 mb-1">Agent Chat</h1>
        <p className="text-slate-600">Natural language interface with AI assistant</p>
      </div>

      <div className="flex gap-2 mb-6">
        <button
          onClick={() => setActiveTab("chat")}
          className={`px-4 py-2 rounded-lg transition-colors ${
            activeTab === "chat"
              ? "bg-[#14B8A6] text-white"
              : "bg-white border border-slate-200 text-slate-700 hover:bg-slate-50"
          }`}
        >
          Chat
        </button>
        <button
          onClick={() => setActiveTab("clarification")}
          className={`px-4 py-2 rounded-lg transition-colors relative ${
            activeTab === "clarification"
              ? "bg-[#14B8A6] text-white"
              : "bg-white border border-slate-200 text-slate-700 hover:bg-slate-50"
          }`}
        >
          Need Clarification
          <span className="ml-2 bg-red-500 text-white text-xs px-2 py-0.5 rounded-full">
            {clarifications.length}
          </span>
        </button>
      </div>

      {activeTab === "chat" && (
        <div className="flex-1 flex gap-6">
          <div className="flex-1 flex flex-col bg-white rounded-lg border border-slate-200 shadow-sm" style={{ width: '66.666%' }}>
            <div className="border-b border-slate-200 px-6 py-4">
              <h2 className="text-slate-900">Conversation</h2>
              <p className="text-sm text-slate-600">Ask questions or paste content for analysis</p>
            </div>

            <div className="flex-1 overflow-auto p-6 space-y-4">
              {messages.map((message, idx) => (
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
                      className={`max-w-2xl rounded-lg p-4 ${
                        message.role === "assistant"
                          ? "bg-slate-50 border border-slate-200"
                          : "bg-blue-600 text-white"
                      }`}
                    >
                      <p className="text-sm whitespace-pre-line">{message.content}</p>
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
                <button className="p-2 text-slate-400 hover:text-slate-600 border border-slate-200 rounded-lg">
                  <Paperclip size={20} />
                </button>
                <input
                  type="text"
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  onKeyPress={(e) => e.key === "Enter" && handleSend()}
                  placeholder="Type your message or paste meeting notes..."
                  className="flex-1 px-4 py-2 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#14B8A6]"
                />
                <button
                  onClick={handleSend}
                  className="px-4 py-2 bg-[#14B8A6] text-white rounded-lg hover:bg-[#0F9488] transition-colors"
                >
                  <Send size={20} />
                </button>
              </div>
              <p className="text-xs text-slate-500 mt-2">
                Tip: Paste meeting notes or emails to automatically extract action items
              </p>
            </div>
          </div>

          <div className="flex flex-col gap-6" style={{ width: '33.333%' }}>
            <div className="bg-white rounded-lg border border-slate-200 shadow-sm p-6">
              <h3 className="text-slate-900 mb-4 flex items-center gap-2">
                <Sparkles size={16} className="text-[#14B8A6]" />
                Context Bar
              </h3>

              <div className="space-y-4">
                <div>
                  <div className="text-xs text-slate-500 mb-2">Current Focus</div>
                  <div className="text-sm bg-blue-50 border border-blue-100 rounded-lg p-3 text-slate-900">
                    Marina Bay Infrastructure (MBI-2026)
                  </div>
                </div>

                <div>
                  <div className="text-xs text-slate-500 mb-2">Detected Mentions</div>
                  <div className="space-y-2">
                    {detectedMentions.map((mention, idx) => (
                      <div key={idx} className="flex items-center gap-2 text-sm">
                        <span className="text-xs bg-slate-100 text-slate-600 px-2 py-1 rounded">
                          {mention.type}
                        </span>
                        <span className="text-slate-900">{mention.name}</span>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            </div>

            <div className="bg-white rounded-lg border border-slate-200 shadow-sm p-6">
              <h3 className="text-slate-900 mb-4 flex items-center gap-2">
                <FileText size={16} className="text-[#14B8A6]" />
                Recent Extractions
              </h3>
              <div className="space-y-3">
                {recentExtractions.map((extraction, idx) => (
                  <div key={idx} className="bg-blue-50 border border-blue-100 rounded-lg p-3">
                    <div className="text-xs text-blue-600 mb-1">{extraction.type}</div>
                    <div className="text-sm text-slate-900 mb-2">{extraction.content}</div>
                    <div className="text-xs text-slate-500">
                      {extraction.source} • {extraction.time}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}

      {activeTab === "clarification" && (
        <div className="flex-1 flex gap-6">
          <div className="flex-1 bg-white rounded-lg border border-slate-200 shadow-sm" style={{ width: '50%' }}>
            <div className="border-b border-slate-200 px-6 py-4">
              <h2 className="text-slate-900">Clarification List</h2>
              <p className="text-sm text-slate-600">Prioritized by urgency</p>
            </div>

            <div className="divide-y divide-slate-100">
              {clarifications.map((clarification) => (
                <div
                  key={clarification.id}
                  onClick={() => setSelectedClarification(clarification.id)}
                  className={`p-4 cursor-pointer transition-colors ${
                    selectedClarification === clarification.id ? "bg-blue-50" : "hover:bg-slate-50"
                  }`}
                >
                  <div className="flex items-start justify-between mb-2">
                    <div className="flex-1">
                      <div className="text-sm text-slate-900 mb-1">{clarification.title}</div>
                      <div className="text-xs text-slate-500">{clarification.id} • {clarification.source}</div>
                    </div>
                    <span
                      className={`text-xs px-2 py-1 rounded ${
                        clarification.urgency === "High"
                          ? "bg-red-50 text-red-700"
                          : clarification.urgency === "Medium"
                          ? "bg-amber-50 text-amber-700"
                          : "bg-blue-50 text-blue-700"
                      }`}
                    >
                      {clarification.urgency}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="flex-1 bg-white rounded-lg border border-slate-200 shadow-sm p-6" style={{ width: '50%' }}>
            {selectedClarificationData ? (
              <div>
                <div className="border-b border-slate-200 pb-4 mb-6">
                  <h2 className="text-slate-900 mb-1">{selectedClarificationData.title}</h2>
                  <p className="text-sm text-slate-600">{selectedClarificationData.id}</p>
                </div>

                <div className="space-y-6">
                  <div>
                    <div className="text-xs text-slate-500 mb-2">Source Context</div>
                    <div className="bg-slate-50 border border-slate-200 rounded-lg p-4">
                      <div className="text-sm text-slate-700 mb-2">{selectedClarificationData.source}</div>
                      <div className="text-sm text-slate-900 italic bg-amber-50 border-l-4 border-amber-400 p-3 rounded">
                        "{selectedClarificationData.snippet}"
                      </div>
                    </div>
                  </div>

                  <div>
                    <div className="text-xs text-slate-500 mb-2">AI Question</div>
                    <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                      <div className="flex items-start gap-2">
                        <Bot size={16} className="text-blue-600 mt-0.5" />
                        <p className="text-sm text-slate-900">{selectedClarificationData.question}</p>
                      </div>
                    </div>
                  </div>

                  <div>
                    <div className="text-xs text-slate-500 mb-2">Your Response</div>
                    <textarea
                      placeholder="Enter your clarification response..."
                      className="w-full px-4 py-3 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#14B8A6] text-sm"
                      rows={4}
                    />
                  </div>

                  <button className="w-full bg-[#14B8A6] text-white px-4 py-3 rounded-lg hover:bg-[#0F9488] transition-colors">
                    Confirm Data
                  </button>
                </div>
              </div>
            ) : (
              <div className="flex items-center justify-center h-full text-slate-400">
                <div className="text-center">
                  <Bot size={48} className="mx-auto mb-4 opacity-50" />
                  <p>Select a clarification request to review</p>
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
