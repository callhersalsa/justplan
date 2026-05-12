import api from "./apiClient";

export interface IngestionResponse {
  id: string;
  message: string;
  status: string;
}

export interface SourceItem {
  id: string;
  name: string;
  type: string;
  createdAt: string;
}

export const IngestionApi = {
  ingestText: (payload: { text: string; projectId: string }) =>
    api.post<IngestionResponse>("/ingestion/text", payload),
  ingestFile: (file: File, projectId: string) => {
    const formData = new FormData();
    formData.append("file", file);
    formData.append("projectId", projectId);
    return api.post<IngestionResponse>("/ingestion/file", formData, {
      headers: { "Content-Type": "multipart/form-data" },
    });
  },
  ingestBatch: (payload: any) => api.post("/ingestion/batch", payload),
  listSources: () => api.get<SourceItem[]>("/ingestion/sources"),
  getSource: (id: string) => api.get<SourceItem>(`/ingestion/sources/${id}`),
  deleteSource: (id: string) => api.delete(`/ingestion/sources/${id}`),
};

export default IngestionApi;