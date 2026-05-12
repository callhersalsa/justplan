import api from "./apiClient";

export interface ProjectSummary {
  project_id: string;
  project_name: string;
}

export interface PersonOut {
  person_id: string;
  display_name: string;
  initials: string;
  role: string;
  discipline: string;
  region: string;
  email: string;
  workload_level: string;
  active_task_count: number;
  projects: ProjectSummary[];
}

export interface PeopleFilters {
  workload_level?: string;
  discipline?: string;
  region?: string;
  project_id?: string;
}

const cleanParams = (params?: PeopleFilters) => {
  if (!params) return {};

  return Object.fromEntries(
    Object.entries(params).filter(
      ([, value]) =>
        value !== undefined &&
        value !== null &&
        value !== ""
    )
  );
};

export const PeopleApi = {
  // =====================================================
  // GET PEOPLE
  // =====================================================

  list: (params?: PeopleFilters) =>
    api.get<PersonOut[]>("/people/", {
      params: cleanParams(params),
    }),

  // =====================================================
  // GET SINGLE PERSON
  // =====================================================

  get: (id: string) =>
    api.get<PersonOut>(`/people/${id}`),

  // =====================================================
  // CREATE PERSON
  // =====================================================

  create: (data: {
    display_name: string;
    role: string;
    discipline: string;
    region: string;
    email: string;
  }) =>
    api.post<PersonOut>(
      "/people/",
      data
    ),

  // =====================================================
  // IMPORT CSV
  // =====================================================

  importCsv: async (form: FormData) => {
    return api.post(
      "/people/import", // Sesuaikan URL (tanpa /api di depan jika baseURL sudah ada /api)
      form, 
      {
        headers: {
          // Menimpa header global agar browser bisa set boundary otomatis
          "Content-Type": "multipart/form-data", 
        },
        // Memastikan Axios tidak menyentuh data FormData ini
        transformRequest: [(data) => data], 
        
        timeout: 120000,
      }
    );
  },

  // =====================================================
  // UPDATE PERSON
  // =====================================================

  update: (
    id: string,
    data: Partial<PersonOut>
  ) =>
    api.patch<PersonOut>(
      `/people/${id}`,
      data
    ),

  // =====================================================
  // DELETE PERSON
  // =====================================================

  remove: (id: string) =>
    api.delete(`/people/${id}`),

  // =====================================================
  // TASKS
  // =====================================================

  getTasks: (id: string) =>
    api.get(`/people/${id}/tasks`),

  // =====================================================
  // WORKLOAD
  // =====================================================

  getWorkload: (id: string) =>
    api.get(`/people/${id}/workload`),
};

export default PeopleApi;