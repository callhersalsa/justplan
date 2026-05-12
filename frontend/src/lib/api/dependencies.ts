import api from "./apiClient";

export interface DependencyOut {
  id: string;
  fromTaskId: string;
  toTaskId: string;
  type: string;
}

export const DependenciesApi = {
  list: () => api.get<DependencyOut[]>("/dependencies/dependencies"),
  create: (data: Partial<DependencyOut>) =>
    api.post<DependencyOut>("/dependencies/dependencies", data),
  get: (id: string) => api.get<DependencyOut>(`/dependencies/dependencies/${id}`),
  update: (id: string, data: Partial<DependencyOut>) =>
    api.patch<DependencyOut>(`/dependencies/dependencies/${id}`, data),
  remove: (id: string) => api.delete(`/dependencies/dependencies/${id}`),
  getUpstream: (taskId: string) =>
    api.get<string[]>(`/dependencies/dependencies/task/${taskId}/upstream`),
  getDownstream: (taskId: string) =>
    api.get<string[]>(`/dependencies/dependencies/task/${taskId}/downstream`),
};

export default DependenciesApi;