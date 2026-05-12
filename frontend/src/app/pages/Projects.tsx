import { useEffect, useRef, useState } from "react";
import {
  Plus,
  X,
  ChevronDown,
  Calendar,
  Users,
} from "lucide-react";

import ProjectsApi from "@/lib/api/projects";

type MemberSummary = {
  person_id?: string;
  display_name?: string;
  initials?: string;
};

type Project = {
  project_id: string;
  project_name: string;
  region: string;
  contract_type: string;
  status?: string;
  progress: number;
  tasks_completed: number;
  tasks_total: number;
  target_end_date: string;
  start_date?: string;
  members: MemberSummary[];
};

export function Projects() {
  // ======================================================
  // STATE
  // ======================================================

  const [projects, setProjects] = useState<Project[]>([]);
  const [loading, setLoading] = useState(true);

  const [showDropdown, setShowDropdown] =
    useState(false);

  const [showManualForm, setShowManualForm] =
    useState(false);

  const [submitting, setSubmitting] =
    useState(false);

  const dropdownRef =
    useRef<HTMLDivElement>(null);

  // ======================================================
  // FORM
  // ======================================================

  const [formData, setFormData] = useState({
    project_name: "",
    region: "",
    start_date: "",
    target_end_date: "",
    contract_type: "",
  });

  // ======================================================
  // LOAD PROJECTS
  // ======================================================

  const loadProjects = async () => {
    try {
      setLoading(true);

      const response =
        await ProjectsApi.list();

      setProjects(response.data || []);
    } catch (error) {
      console.error(error);
      alert("Failed to load projects");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadProjects();
  }, []);

  // ======================================================
  // CLOSE DROPDOWN
  // ======================================================

  useEffect(() => {
    const handleClickOutside = (
      event: MouseEvent
    ) => {
      if (
        dropdownRef.current &&
        !dropdownRef.current.contains(
          event.target as Node
        )
      ) {
        setShowDropdown(false);
      }
    };

    document.addEventListener(
      "mousedown",
      handleClickOutside
    );

    return () => {
      document.removeEventListener(
        "mousedown",
        handleClickOutside
      );
    };
  }, []);

  // ======================================================
  // CREATE PROJECT
  // ======================================================

  const handleCreateProject = async () => {
    if (
      !formData.project_name ||
      !formData.region ||
      !formData.start_date ||
      !formData.target_end_date ||
      !formData.contract_type
    ) {
      alert("Please fill all fields");
      return;
    }

    try {
      setSubmitting(true);

      await ProjectsApi.create({
        project_name: formData.project_name,
        region: formData.region,
        start_date: formData.start_date,
        target_end_date:
          formData.target_end_date,
        contract_type:
          formData.contract_type,
      });

      await loadProjects();

      setFormData({
        project_name: "",
        region: "",
        start_date: "",
        target_end_date: "",
        contract_type: "",
      });

      setShowManualForm(false);
    } catch (error) {
      console.error(error);
      alert("Failed to create project");
    } finally {
      setSubmitting(false);
    }
  };

  // ======================================================
  // STATUS COLOR
  // ======================================================

  const getStatusClasses = (
    status?: string
  ) => {
    switch (
      status?.toLowerCase()
    ) {
      case "critical":
        return "bg-red-50 text-red-700";

      case "at risk":
        return "bg-amber-50 text-amber-700";

      default:
        return "bg-green-50 text-green-700";
    }
  };

  const getProgressColor = (
    status?: string
  ) => {
    switch (
      status?.toLowerCase()
    ) {
      case "critical":
        return "bg-red-500";

      case "at risk":
        return "bg-amber-500";

      default:
        return "bg-green-500";
    }
  };

  // ======================================================
  // UI
  // ======================================================

  return (
    <div className="p-8">
      {/* HEADER */}

      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl font-semibold text-slate-900 mb-1">
            Projects
          </h1>

          <p className="text-slate-600">
            Active infrastructure and
            engineering initiatives
          </p>
        </div>

        {/* ADD BUTTON */}

        <div
          className="relative"
          ref={dropdownRef}
        >
          <button
            onClick={() =>
              setShowDropdown(
                !showDropdown
              )
            }
            className="flex items-center gap-2 bg-[#14B8A6] text-white px-4 py-2 rounded-lg hover:bg-[#0F9488]"
          >
            <Plus size={18} />
            New Project
            <ChevronDown size={16} />
          </button>

          {showDropdown && (
            <div className="absolute right-0 mt-2 w-56 bg-white rounded-lg border border-slate-200 shadow-lg z-50 overflow-hidden">
              <button
                onClick={() => {
                  setShowDropdown(false);
                  setShowManualForm(true);
                }}
                className="w-full px-4 py-3 text-left hover:bg-slate-50 flex items-center gap-2 text-sm"
              >
                <Plus size={16} />
                Add Manually
              </button>
            </div>
          )}
        </div>
      </div>

      {/* LOADING */}

      {loading ? (
        <div className="bg-white border border-slate-200 rounded-lg p-10 text-center text-slate-500">
          Loading projects...
        </div>
      ) : projects.length === 0 ? (
        <div className="bg-white border border-slate-200 rounded-lg p-10 text-center text-slate-500">
          No projects found
        </div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-2 xl:grid-cols-3 gap-6">
          {projects.map((project) => (
            <div
              key={project.project_id}
              className="bg-white rounded-xl p-6 border border-slate-200 shadow-sm hover:shadow-md transition-all"
            >
              {/* TOP */}

              <div className="flex items-start justify-between mb-4">
                <div>
                  <div className="text-xs text-slate-500 mb-1">
                    {project.project_id}
                  </div>

                  <h3 className="text-lg font-semibold text-slate-900">
                    {project.project_name}
                  </h3>
                </div>

                <div
                  className={`text-xs px-2 py-1 rounded-full ${getStatusClasses(
                    project.status
                  )}`}
                >
                  {project.status ||
                    "On Track"}
                </div>
              </div>

              {/* PROGRESS */}

              <div className="mb-5">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-sm text-slate-600">
                    Progress
                  </span>

                  <span className="text-sm font-medium text-slate-900">
                    {project.progress}%
                  </span>
                </div>

                <div className="w-full bg-slate-100 rounded-full h-2">
                  <div
                    className={`h-2 rounded-full ${getProgressColor(
                      project.status
                    )}`}
                    style={{
                      width: `${project.progress}%`,
                    }}
                  />
                </div>

                <div className="text-xs text-slate-500 mt-1">
                  {
                    project.tasks_completed
                  }{" "}
                  of{" "}
                  {
                    project.tasks_total
                  }{" "}
                  tasks completed
                </div>
              </div>

              {/* INFO */}

              <div className="space-y-3 mb-5">
                <div className="flex items-center gap-2 text-sm text-slate-600">
                  <Calendar size={15} />

                  Due{" "}
                  {project.target_end_date}
                </div>

                <div className="text-sm text-slate-600">
                  Region:{" "}
                  <span className="text-slate-900">
                    {project.region}
                  </span>
                </div>

                <div className="text-sm text-slate-600">
                  Contract:{" "}
                  <span className="text-slate-900">
                    {
                      project.contract_type
                    }
                  </span>
                </div>
              </div>

              {/* MEMBERS */}

              <div className="flex items-center gap-2 pt-4 border-t border-slate-100">
                <Users
                  size={16}
                  className="text-slate-400"
                />

                <div className="flex -space-x-2">
                  {project.members
                    ?.slice(0, 5)
                    .map(
                      (
                        member,
                        idx
                      ) => (
                        <div
                          key={idx}
                          className="w-7 h-7 rounded-full bg-slate-200 border-2 border-white flex items-center justify-center text-xs text-slate-700"
                        >
                          {member.initials ||
                            member.display_name?.charAt(
                              0
                            ) ||
                            "?"}
                        </div>
                      )
                    )}
                </div>

                <span className="text-xs text-slate-500 ml-1">
                  {
                    project.members
                      ?.length
                  }{" "}
                  members
                </span>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* ADD FORM */}

      {showManualForm && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
          <div className="bg-white rounded-xl p-6 w-full max-w-md">
            <div className="flex items-center justify-between mb-6">
              <h3 className="text-lg font-semibold text-slate-900">
                Add New Project
              </h3>

              <button
                onClick={() =>
                  setShowManualForm(
                    false
                  )
                }
              >
                <X size={20} />
              </button>
            </div>

            <div className="space-y-4">
              {/* PROJECT NAME */}

              <div>
                <label className="block text-sm text-slate-700 mb-1">
                  Project Name
                </label>

                <input
                  type="text"
                  value={
                    formData.project_name
                  }
                  onChange={(e) =>
                    setFormData({
                      ...formData,
                      project_name:
                        e.target.value,
                    })
                  }
                  className="w-full px-3 py-2 border border-slate-200 rounded-lg"
                  placeholder="Project Name"
                />
              </div>

              {/* REGION */}

              <div>
                <label className="block text-sm text-slate-700 mb-1">
                  Region
                </label>

                <input
                  type="text"
                  value={
                    formData.region
                  }
                  onChange={(e) =>
                    setFormData({
                      ...formData,
                      region:
                        e.target.value,
                    })
                  }
                  className="w-full px-3 py-2 border border-slate-200 rounded-lg"
                  placeholder="Region"
                />
              </div>

              {/* START DATE */}

              <div>
                <label className="block text-sm text-slate-700 mb-1">
                  Start Date
                </label>

                <input
                  type="date"
                  value={
                    formData.start_date
                  }
                  onChange={(e) =>
                    setFormData({
                      ...formData,
                      start_date:
                        e.target.value,
                    })
                  }
                  className="w-full px-3 py-2 border border-slate-200 rounded-lg"
                />
              </div>

              {/* END DATE */}

              <div>
                <label className="block text-sm text-slate-700 mb-1">
                  Target End Date
                </label>

                <input
                  type="date"
                  value={
                    formData.target_end_date
                  }
                  onChange={(e) =>
                    setFormData({
                      ...formData,
                      target_end_date:
                        e.target.value,
                    })
                  }
                  className="w-full px-3 py-2 border border-slate-200 rounded-lg"
                />
              </div>

              {/* CONTRACT */}

              <div>
                <label className="block text-sm text-slate-700 mb-1">
                  Contract Type
                </label>

                <select
                  value={
                    formData.contract_type
                  }
                  onChange={(e) =>
                    setFormData({
                      ...formData,
                      contract_type:
                        e.target.value,
                    })
                  }
                  className="w-full px-3 py-2 border border-slate-200 rounded-lg"
                >
                  <option value="">
                    Select Contract
                  </option>

                  <option value="Design">
                    Design
                  </option>

                  <option value="Design-Build">
                    Design-Build
                  </option>

                  <option value="EPC">
                    EPC
                  </option>
                </select>
              </div>

              {/* ACTIONS */}

              <div className="flex gap-3 pt-4">
                <button
                  onClick={() =>
                    setShowManualForm(
                      false
                    )
                  }
                  className="flex-1 border border-slate-200 py-2 rounded-lg"
                >
                  Cancel
                </button>

                <button
                  onClick={
                    handleCreateProject
                  }
                  disabled={submitting}
                  className="flex-1 bg-[#14B8A6] text-white py-2 rounded-lg hover:bg-[#0F9488] disabled:opacity-50"
                >
                  {submitting
                    ? "Creating..."
                    : "Create Project"}
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}