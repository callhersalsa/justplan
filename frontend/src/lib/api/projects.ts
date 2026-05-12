import api from "./apiClient";

// =========================================================
// TYPES
// =========================================================

export interface ProjectCardOut {
  project_id: string;
  project_name: string;
  status: string;
  progress: number;
  region: string;
  contract_type: string;
  start_date: string;
  target_end_date: string;
  member_count: number;
}

export interface ProjectDetailOut {
  project_id: string;
  project_name: string;
  description?: string;
  status: string;
  progress: number;
  region: string;
  contract_type: string;
  start_date: string;
  target_end_date: string;
  member_count: number;
  created_at: string;
  updated_at: string;
}

export interface ProjectCreate {
  project_name: string;
  description?: string;
  region: string;
  contract_type: string;
  start_date: string;
  target_end_date: string;
}

export interface ImportProjectsResponse {
  success: boolean;
  imported: number;
}

// =========================================================
// API
// =========================================================

const ProjectsApi = {
  // =======================================================
  // LIST PROJECTS
  // =======================================================

  list: (filters?: {
    status?: string;
    region?: string;
    contract_type?: string;
  }) =>
    api.get<ProjectCardOut[]>("/projects", {
      params: filters,
      timeout: 60000,
    }),

  // =======================================================
  // GET PROJECT DETAIL
  // =======================================================

  get: (projectId: string) =>
    api.get<ProjectDetailOut>(
      `/projects/${projectId}`,
      {
        timeout: 60000,
      }
    ),

  // =======================================================
  // CREATE PROJECT
  // =======================================================

  create: (data: ProjectCreate) =>
    api.post<ProjectCardOut>(
      "/projects",
      data,
      {
        timeout: 60000,
      }
    ),

  // =======================================================
  // IMPORT CSV
  // =======================================================

  // importCsv: async (form: FormData) => {
  //   return api.post<ImportProjectsResponse>(
  //     "/projects/import",
  //     form, 
  //     {
  //       // KUNCINYA DI SINI:
  //       headers: {
  //         // Kita timpa (override) header global dengan 'undefined'
  //         // Ini memaksa Axios/Browser untuk mendeteksi secara otomatis 
  //         // bahwa ini adalah file, dan menambahkan 'boundary' yang hilang tadi.
  //         "Content-Type": "multipart/form-data", 
  //       },
  //       // Tambahkan ini jika versi Axios kamu masih keras kepala
  //       transformRequest: [(data) => data], 
        
  //       timeout: 120000,
  //     }
  //   );
  // },

  // =======================================================
  // DELETE PROJECT
  // =======================================================

  remove: (projectId: string) =>
    api.delete(
      `/projects/${projectId}`,
      {
        timeout: 60000,
      }
    ),
};

export default ProjectsApi;