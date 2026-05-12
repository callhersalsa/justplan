import api from "./apiClient";

export interface ApprovalOut {
  id: string;
  title: string;
  status: string;
  requester: string;
}
export interface SimulationResult {
  impact: string;
  score: number;
}

export const ApprovalsApi = {
  list: () => api.get<ApprovalOut[]>("/approvals"),
  get: (id: string) => api.get<ApprovalOut>(`/approvals/${id}`),
  countPending: () => api.get<{ count: number }>("/approvals/count/pending"),
  approve: (id: string) => api.post(`/approvals/${id}/approve`),
  reject: (id: string) => api.post(`/approvals/${id}/reject`),
  simulate: (id: string) => api.post<SimulationResult>(`/approvals/${id}/simulate`),
  getSources: (id: string) => api.get(`/approvals/${id}/sources`),
  getClarifications: (id: string) => api.get(`/approvals/${id}/clarifications`),
};

export default ApprovalsApi;