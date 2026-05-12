import { useState } from "react";

import {
  Plus,
  X,
  Filter,
  AlertCircle,
  ChevronDown,
} from "lucide-react";

import {
  useQuery,
  useMutation,
  useQueryClient,
} from "@tanstack/react-query";

import PeopleApi, { PersonOut } from "@/lib/api/people";

const PAGE_SIZE = 50;

export function People() {
  const queryClient = useQueryClient();

  // ======================================================
  // PAGINATION
  // ======================================================

  const [page, setPage] = useState(1);

  // ======================================================
  // MODALS
  // ======================================================

  const [showAddForm, setShowAddForm] = useState(false);
  const [showAddDropdown, setShowAddDropdown] = useState(false);
  const [showFilters, setShowFilters] = useState(false);

  // ======================================================
  // FILTERS
  // ======================================================

  const [tempFilters, setTempFilters] = useState({
    workload_level: "",
    discipline: "",
    region: "",
    project_id: "",
  });

  const [appliedFilters, setAppliedFilters] = useState({
    workload_level: "",
    discipline: "",
    region: "",
    project_id: "",
  });

  // ======================================================
  // FORM DATA
  // ======================================================

  const [formData, setFormData] = useState({
    display_name: "",
    role: "",
    discipline: "",
    region: "",
    email: "",
  });

  // ======================================================
  // GET PEOPLE
  // ======================================================

  const {
    data: team = [],
    isLoading,
    isError,
    error,
  } = useQuery<PersonOut[]>({
    queryKey: ["people", appliedFilters, page],

    queryFn: async () => {
      const response = await PeopleApi.list({
        ...appliedFilters,
        page,
        page_size: PAGE_SIZE,
      });

      console.log("API RESPONSE:", response.data);

      // Backend returns ARRAY directly
      return Array.isArray(response.data)
        ? response.data
        : [];
    },

    staleTime: 1000 * 60 * 5,
    gcTime: 1000 * 60 * 30,

    retry: 2,

    refetchOnWindowFocus: false,
    refetchOnReconnect: false,

    placeholderData: (previousData) =>
      previousData ?? [],
  });

  // ======================================================
  // PAGINATION
  // ======================================================

  const hasNextPage = team.length === PAGE_SIZE;

  // ======================================================
  // CREATE PERSON
  // ======================================================

  const createMutation = useMutation({
    mutationFn: async () => {
      return await PeopleApi.create(formData);
    },

    onSuccess: async () => {
      await queryClient.invalidateQueries({
        queryKey: ["people"],
      });

      setShowAddForm(false);

      setFormData({
        display_name: "",
        role: "",
        discipline: "",
        region: "",
        email: "",
      });

      alert("Person created successfully");
    },

    onError: (err) => {
      console.error(err);
      alert("Failed to create person");
    },
  });

  // ======================================================
  // HANDLERS
  // ======================================================

  const handleCreate = () => {
    if (
      !formData.display_name ||
      !formData.role ||
      !formData.discipline ||
      !formData.region ||
      !formData.email
    ) {
      alert("Please fill all fields");
      return;
    }

    createMutation.mutate();
  };

  const handleApplyFilters = () => {
    setAppliedFilters(tempFilters);

    setPage(1);

    setShowFilters(false);
  };

  // ======================================================
  // WORKLOAD STYLE
  // ======================================================

  const getWorkloadStyle = (level?: string) => {
    switch (level) {
      case "Low":
        return "bg-green-50 text-green-700";

      case "Moderate":
      case "Medium":
        return "bg-amber-50 text-amber-700";

      case "High":
        return "bg-red-50 text-red-700";

      case "Overloaded":
        return "bg-red-100 text-red-900 border border-red-200 font-semibold";

      default:
        return "bg-slate-100 text-slate-700";
    }
  };

  const getAlertColor = (level?: string) => {
    switch (level) {
      case "Moderate":
      case "Medium":
        return "text-amber-500";

      case "High":
      case "Overloaded":
        return "text-red-500";

      default:
        return "";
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
          <h1 className="text-slate-900 mb-1">
            People
          </h1>

          <p className="text-slate-600">
            Team capacity and resource allocation
          </p>
        </div>

        <div className="flex items-center gap-3">
          {/* FILTER */}
          <div className="relative">
            <button
              onClick={() =>
                setShowFilters(!showFilters)
              }
              className="flex items-center gap-2 px-3 py-2 border border-slate-200 rounded-lg text-sm text-slate-700 hover:bg-slate-50"
            >
              <Filter size={16} />
              Filter
            </button>

            {showFilters && (
              <div className="absolute right-0 mt-2 w-72 bg-white rounded-lg border border-slate-200 shadow-lg z-20 p-4 space-y-4">
                <div>
                  <label className="text-xs text-slate-500 mb-1 block">
                    Workload Level
                  </label>

                  <select
                    value={tempFilters.workload_level}
                    onChange={(e) =>
                      setTempFilters({
                        ...tempFilters,
                        workload_level:
                          e.target.value,
                      })
                    }
                    className="w-full px-3 py-2 border border-slate-200 rounded-lg"
                  >
                    <option value="">All</option>
                    <option value="Low">Low</option>
                    <option value="Moderate">
                      Moderate
                    </option>
                    <option value="High">
                      High
                    </option>
                  </select>
                </div>

                <div>
                  <label className="text-xs text-slate-500 mb-1 block">
                    Discipline
                  </label>

                  <input
                    value={tempFilters.discipline}
                    onChange={(e) =>
                      setTempFilters({
                        ...tempFilters,
                        discipline:
                          e.target.value,
                      })
                    }
                    className="w-full px-3 py-2 border border-slate-200 rounded-lg"
                  />
                </div>

                <div>
                  <label className="text-xs text-slate-500 mb-1 block">
                    Region
                  </label>

                  <input
                    value={tempFilters.region}
                    onChange={(e) =>
                      setTempFilters({
                        ...tempFilters,
                        region: e.target.value,
                      })
                    }
                    className="w-full px-3 py-2 border border-slate-200 rounded-lg"
                  />
                </div>

                <div className="flex gap-2">
                  <button
                    onClick={() => {
                      setTempFilters({
                        workload_level: "",
                        discipline: "",
                        region: "",
                        project_id: "",
                      });

                      setAppliedFilters({
                        workload_level: "",
                        discipline: "",
                        region: "",
                        project_id: "",
                      });

                      setPage(1);
                    }}
                    className="flex-1 border border-slate-200 rounded-lg py-2 text-sm"
                  >
                    Reset
                  </button>

                  <button
                    onClick={handleApplyFilters}
                    className="flex-1 bg-[#14B8A6] text-white rounded-lg py-2 text-sm"
                  >
                    Apply
                  </button>
                </div>
              </div>
            )}
          </div>

          {/* ADD */}
          <div className="relative">
            <button
              onClick={() =>
                setShowAddDropdown(
                  !showAddDropdown
                )
              }
              className="flex items-center gap-2 bg-[#14B8A6] text-white px-4 py-2 rounded-lg hover:bg-[#0F9488]"
            >
              <Plus size={16} />
              Add Person
              <ChevronDown size={16} />
            </button>

            {showAddDropdown && (
              <div className="absolute right-0 mt-2 w-48 bg-white rounded-lg border border-slate-200 shadow-lg z-10">
                <button
                  onClick={() => {
                    setShowAddDropdown(false);
                    setShowAddForm(true);
                  }}
                  className="w-full text-left px-4 py-2 hover:bg-slate-50 text-sm flex items-center gap-2"
                >
                  <Plus size={16} />
                  Add Manually
                </button>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* TABLE */}
      <div className="bg-white rounded-lg border border-slate-200 shadow-sm overflow-hidden">
        <div className="border-b border-slate-200 bg-slate-50">
          <div className="grid grid-cols-12 gap-4 px-6 py-3 text-xs text-slate-600">
            <div className="col-span-3">
              Name & Role
            </div>

            <div className="col-span-1">
              Discipline
            </div>

            <div className="col-span-2">
              Workload Level
            </div>

            <div className="col-span-1">
              Active Tasks
            </div>

            <div className="col-span-2">
              Projects
            </div>

            <div className="col-span-1">
              Region
            </div>

            <div className="col-span-2">
              Contact
            </div>
          </div>
        </div>

        <div className="divide-y divide-slate-100">
          {isLoading ? (
            <div className="p-10 text-center text-slate-500">
              Loading people...
            </div>
          ) : isError ? (
            <div className="p-10 text-center text-red-500">
              Failed to load people
              <div className="text-xs mt-2">
                {String(error)}
              </div>
            </div>
          ) : team.length === 0 ? (
            <div className="p-10 text-center text-slate-500">
              No people found
            </div>
          ) : (
            team.map((person: PersonOut) => (
              <div
                key={person.person_id}
                className="grid grid-cols-12 gap-4 px-6 py-4 hover:bg-slate-50"
              >
                {/* NAME */}
                <div className="col-span-3 flex items-center gap-3 min-w-0">
                  <div className="w-10 h-10 rounded-full bg-slate-200 flex items-center justify-center">
                    {person.initials}
                  </div>

                  <div className="min-w-0">
                    <div className="text-sm text-slate-900 truncate">
                      {person.display_name}
                    </div>

                    <div className="text-xs text-slate-500 truncate">
                      {person.role}
                    </div>
                  </div>
                </div>

                {/* DISCIPLINE */}
                <div className="col-span-1 flex items-center">
                  <div className="text-sm text-slate-700 truncate">
                    {person.discipline}
                  </div>
                </div>

                {/* WORKLOAD */}
                <div className="col-span-2 flex items-center gap-2">
                  <span
                    className={`text-xs px-2 py-1 rounded ${getWorkloadStyle(
                      person.workload_level
                    )}`}
                  >
                    {person.workload_level}
                  </span>

                  {person.workload_level !==
                    "Low" && (
                    <AlertCircle
                      size={14}
                      className={getAlertColor(
                        person.workload_level
                      )}
                    />
                  )}
                </div>

                {/* TASKS */}
                <div className="col-span-1 flex items-center">
                  <div className="text-sm text-slate-700">
                    {
                      person.active_task_count
                    }{" "}
                    tasks
                  </div>
                </div>

                {/* PROJECTS */}
                <div className="col-span-2">
                  <div className="flex flex-wrap gap-1">
                    {person.projects?.map(
                      (project: string) => (
                        <span
                          key={project}
                          className="text-xs bg-slate-100 text-slate-700 px-2 py-1 rounded"
                        >
                          {project}
                        </span>
                      )
                    )}
                  </div>
                </div>

                {/* REGION */}
                <div className="col-span-1 flex items-center">
                  <div className="text-sm text-slate-700">
                    {person.region}
                  </div>
                </div>

                {/* EMAIL */}
                <div className="col-span-2 flex items-center min-w-0">
                  <div className="text-sm text-slate-600 truncate">
                    {person.email}
                  </div>
                </div>
              </div>
            ))
          )}
        </div>
      </div>

      {/* PAGINATION */}
      <div className="flex items-center justify-between mt-6">
        <div className="text-sm text-slate-500">
          Page {page}
        </div>

        <div className="flex gap-2">
          <button
            disabled={page === 1}
            onClick={() =>
              setPage((prev) =>
                Math.max(prev - 1, 1)
              )
            }
            className="px-4 py-2 border border-slate-200 rounded-lg disabled:opacity-50"
          >
            Previous
          </button>

          <button
            disabled={!hasNextPage}
            onClick={() =>
              setPage((prev) => prev + 1)
            }
            className="px-4 py-2 border border-slate-200 rounded-lg disabled:opacity-50"
          >
            Next
          </button>
        </div>
      </div>

      {/* ADD FORM */}
      {showAddForm && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 w-full max-w-md">
            <div className="flex items-center justify-between mb-6">
              <h3 className="text-slate-900">
                Add New Person
              </h3>

              <button
                onClick={() =>
                  setShowAddForm(false)
                }
                className="text-slate-400"
              >
                <X size={20} />
              </button>
            </div>

            <div className="space-y-4">
              <input
                value={formData.display_name}
                onChange={(e) =>
                  setFormData({
                    ...formData,
                    display_name:
                      e.target.value,
                  })
                }
                placeholder="Display Name"
                className="w-full border px-3 py-2 rounded-lg"
              />

              <input
                value={formData.role}
                onChange={(e) =>
                  setFormData({
                    ...formData,
                    role: e.target.value,
                  })
                }
                placeholder="Role"
                className="w-full border px-3 py-2 rounded-lg"
              />

              <input
                value={formData.discipline}
                onChange={(e) =>
                  setFormData({
                    ...formData,
                    discipline:
                      e.target.value,
                  })
                }
                placeholder="Discipline"
                className="w-full border px-3 py-2 rounded-lg"
              />

              <input
                value={formData.region}
                onChange={(e) =>
                  setFormData({
                    ...formData,
                    region: e.target.value,
                  })
                }
                placeholder="Region"
                className="w-full border px-3 py-2 rounded-lg"
              />

              <input
                value={formData.email}
                onChange={(e) =>
                  setFormData({
                    ...formData,
                    email: e.target.value,
                  })
                }
                placeholder="Email"
                className="w-full border px-3 py-2 rounded-lg"
              />

              <button
                onClick={handleCreate}
                disabled={
                  createMutation.isPending
                }
                className="w-full bg-[#14B8A6] text-white py-2 rounded-lg disabled:opacity-50"
              >
                {createMutation.isPending
                  ? "Adding..."
                  : "Add Person"}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}