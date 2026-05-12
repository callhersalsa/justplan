import api from "./apiClient";

export interface SnapshotOut {
  id: string;
  taskId: string;
  projectId: string;
  snapshotType: string;
  createdAt: string;
}

export interface SnapshotComparisonOut {
  taskId: string;
  hasChanges: boolean;
  diffs: Record<string, { oldValue: string; newValue: string }>;
}

export const SnapshotsApi = {
  getTaskSnapshots: (taskId: string) =>
    api.get<SnapshotOut[]>(`/snapshots/snapshots/task/${taskId}`),
  getTaskDiff: (taskId: string) =>
    api.get<SnapshotComparisonOut>(`/snapshots/snapshots/task/${taskId}/diff`),
  getProjectSnapshots: (projectId: string) =>
    api.get<SnapshotOut[]>(`/snapshots/snapshots/project/${projectId}`),
  createBaseline: (taskId: string, payload?: any) =>
    api.post<SnapshotOut>(`/snapshots/snapshots/task/${taskId}/baseline`, payload),
};

export default SnapshotsApi;