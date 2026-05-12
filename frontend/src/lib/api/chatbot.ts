import api from "./apiClient";

export interface ChatMessage {
  role: "user" | "assistant";
  content: string;
  timestamp: string;
}

export interface ChatSessionOut {
  id: string;
  messages: ChatMessage[];
}
export interface ClarificationOut {
  id: string;
  question: string;
  answer?: string;
}

export const ChatbotApi = {
  sendChat: (payload: { message: string; sessionId?: string }) =>
    api.post<ChatMessage>("/chatbot/chat", payload),
  getChatSession: (id: string) =>
    api.get<ChatSessionOut>(`/chatbot/chat/session/${id}`),
  deleteChatSession: (id: string) =>
    api.delete(`/chatbot/chat/session/${id}`),
  listClarifications: () =>
    api.get<ClarificationOut[]>("/chatbot/clarifications"),
  getClarification: (id: string) =>
    api.get<ClarificationOut>(`/chatbot/clarifications/${id}`),
  answerClarification: (id: string, payload: { answer: string }) =>
    api.post(`/chatbot/clarifications/${id}/answer`, payload),
};

export default ChatbotApi;