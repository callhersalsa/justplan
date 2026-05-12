import api from "./apiClient";

/* =========================================================
    TYPES
========================================================= */

export type TaskFilters = {
  project_id?: string;
  owner_id?: string;
  discipline?: string;
  status?: string;
  priority?: string;
  situation?: string;
};

export type TaskCreate = {
  task_title: string;
  project_id: string;
  owner_id: string;
  discipline: string;
  priority: string;
  planned_start: string;
  due_date: string;
};

export type Task = {
  task_id: string;
  task_title: string;
  project_id: string;
  owner_id: string;
  discipline: string;
  status: string;
  priority: string;
  situation: string;
  percent_complete: number;
  planned_start: string;
  due_date: string;
};

/* DETAIL TYPE (biar aman untuk getById) */
export type TaskDetail = Task & {
  owner_name: string;
  notes?: string;
  dependencies?: any[];
  ai_insights?: string;
  change_log?: any[];
};

export type ProjectInfo = {
  project_id: string;
  project_name: string;
};

export type PersonInfo = {
  person_id: string;
  display_name: string;
};

/* =========================================================
    TASKS API
========================================================= */

export const getTasks = async (filters: TaskFilters = {}): Promise<Task[]> => {
  const { data } = await api.get<Task[]>("/tasks", {
    params: filters,
  });
  return data;
};

/* ✅ INI YANG KAMU TAMBAH */
export const getTaskById = async (task_id: string): Promise<TaskDetail> => {
  const { data } = await api.get<TaskDetail>(`/tasks/${task_id}`);
  return data;
};

export const createTask = async (taskData: TaskCreate): Promise<Task> => {
  const { data } = await api.post<Task>("/tasks", taskData);
  return data;
};

/* =========================================================
    PROJECTS & PEOPLE INFO
========================================================= */

export const getProjectsInfo = async (): Promise<ProjectInfo[]> => {
  const { data } = await api.get<ProjectInfo[]>("/projects/projectsinfo");
  return data;
};

export const getUsersInfo = async (): Promise<PersonInfo[]> => {
  const { data } = await api.get<PersonInfo[]>("/people/usersinfo");
  return data;
};

/* =========================================================
    EXPORT WRAPPER (FIXED)
========================================================= */

const TasksApi = {
  getTasks,
  getTaskById,   // ✅ FIXED (sebelumnya ERROR)
  createTask,
  getProjectsInfo,
  getUsersInfo,
};

export default TasksApi;