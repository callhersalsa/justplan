import api from "./apiClient";

export interface MetricItem {
  key: string;
  value: number;
}
export interface RiskItem {
  id: string;
  title: string;
  level: string;
}
export interface AgentActivityItem {
  agent: string;
  actions: number;
}

export const DashboardApi = {
  getDashboard: () => api.get("/dashboard/dashboard"),
  getMetrics: () => api.get<MetricItem[]>("/dashboard/dashboard/metrics"),
  getProjectHealth: () => api.get("/dashboard/dashboard/project-health"),
  getTopRisks: () => api.get<RiskItem[]>("/dashboard/dashboard/top-risks"),
  getAgentActivity: () => api.get<AgentActivityItem[]>("/dashboard/dashboard/agent-activity"),
  getRequiresAction: () => api.get("/dashboard/dashboard/requires-action"),
  getUpcomingDeadlines: () => api.get("/dashboard/dashboard/upcoming-deadlines"),
  getWeeklyReport: () => api.get("/dashboard/dashboard/weekly-report"),
};

export default DashboardApi;