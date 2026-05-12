import { useState, useEffect } from "react";
import { Filter, List, GanttChartIcon, ChevronRight, AlertCircle, Clock, Plus, X } from "lucide-react";
import { GanttChart } from "../components/GanttChart";
import { getTasks, createTask, getProjectsInfo, getUsersInfo, getTaskById } from "../../lib/api/tasks";

const DISCIPLINES = {
  PMO: "PMO",
  MEP: "MEP",
  DIGITAL: "Digital",
  CIVIL: "Civil",
  SUSTAINABILITY: "Sustainability",
  ARCHITECTURE: "Architecture",
  COST: "Cost",
  STRUCTURAL: "Structural",
} as const;

const PRIORITIES = {
  LOW: "Low",
  MEDIUM: "Medium",
  HIGH: "High",
  CRITICAL: "Critical",
} as const;

const STATUSES = {
  NOT_STARTED: "Not Started",
  IN_PROGRESS: "In Progress",
  BLOCKED: "Blocked",
  DONE: "Done",
} as const;

interface TaskDependency {
  dependency_id: string;
  task_id: string;
  task_title: string;
  dependency_type: string;
  direction: string;
}

interface TaskDetail {
  task_id: string;
  task_title: string;
  project_id: string;
  owner_id: string;
  owner_name: string;
  discipline: string;
  priority: string;
  planned_start: string;
  planned_due: string;
  status: string;
  percent_complete: number;
  situation: string;
  notes: string;
  dependencies: TaskDependency[];
  ai_insights: string;
  change_log: any[];
}

export function Tasks() {
  const [view, setView] = useState<"list" | "gantt">("list");
  const [selectedTask, setSelectedTask] = useState<string | null>(null);
  const [selectedTaskDetail, setSelectedTaskDetail] = useState<TaskDetail | null>(null);
  const [loadingDetail, setLoadingDetail] = useState(false);
  const [showAddTaskForm, setShowAddTaskForm] = useState(false);
  const [showFilterDropdown, setShowFilterDropdown] = useState(false);
  const [showCriticalPath, setShowCriticalPath] = useState(true);

  const [tasks, setTasks] = useState<Task[]>([]);
  const [projects, setProjects] = useState<ProjectInfo[]>([]);
  const [users, setUsers] = useState<PersonInfo[]>([]);
  const [loading, setLoading] = useState(true);

  const [filters, setFilters] = useState<TaskFilters>({});
  const [formData, setFormData] = useState<TaskCreate>({
    task_title: "",
    project_id: "",
    owner_id: "",
    discipline: "",
    priority: "",
    planned_start: "",
    planned_due: "",
  });

  useEffect(() => {
    loadData();
  }, [filters]);

  useEffect(() => {
    loadDropdownData();
  }, []);

  useEffect(() => {
    if (selectedTask) {
      loadTaskDetail(selectedTask);
    } else {
      setSelectedTaskDetail(null);
    }
  }, [selectedTask]);

  const loadData = async () => {
    try {
      setLoading(true);
      const data = await getTasks(filters);
      setTasks(data);
    } catch (error) {
      console.error("Failed to load tasks:", error);
    } finally {
      setLoading(false);
    }
  };

  const loadDropdownData = async () => {
    try {
      const [projectsData, usersData] = await Promise.all([
        getProjectsInfo(),
        getUsersInfo(),
      ]);
      setProjects(projectsData);
      setUsers(usersData);
    } catch (error) {
      console.error("Failed to load dropdown data:", error);
    }
  };

  const loadTaskDetail = async (taskId: string) => {
    try {
      setLoadingDetail(true);
      const data = await getTaskById(taskId);
      setSelectedTaskDetail(data);
    } catch (error) {
      console.error("Failed to load task detail:", error);
      setSelectedTaskDetail(null);
    } finally {
      setLoadingDetail(false);
    }
  };

  const handleCreateTask = async () => {
    try {
      await createTask(formData);
      setShowAddTaskForm(false);
      setFormData({
        task_title: "",
        project_id: "",
        owner_id: "",
        discipline: "",
        priority: "",
        planned_start: "",
        planned_due: "",
      });
      loadData();
    } catch (error) {
      console.error("Failed to create task:", error);
      alert("Failed to create task. Please try again.");
    }
  };

  const handleFilterChange = (key: keyof TaskFilters, value: string) => {
    setFilters((prev) => ({
      ...prev,
      [key]: value || undefined,
    }));
  };

  const clearFilters = () => {
    setFilters({});
  };

  const getOwnerName = (ownerId: string) => {
    return users.find((u) => u.person_id === ownerId)?.display_name || ownerId;
  };

  const getOwnerInitials = (name: string) => {
    return name
      .split(" ")
      .map((n) => n[0])
      .join("")
      .toUpperCase()
      .slice(0, 2);
  };

  const statusColors: Record<string, string> = {
    "In Progress": "bg-blue-50 text-blue-700 border-blue-200",
    "Not Started": "bg-slate-50 text-slate-700 border-slate-200",
    "Blocked": "bg-red-50 text-red-700 border-red-200",
    "Done": "bg-green-50 text-green-700 border-green-200",
  };

  const situationColors: Record<string, string> = {
    "On Track": "bg-green-50 text-green-700",
    "At Risk": "bg-amber-50 text-amber-700",
    "Critical": "bg-red-50 text-red-700",
  };

  const priorityColors: Record<string, string> = {
    Critical: "text-red-600",
    High: "text-amber-600",
    Medium: "text-blue-600",
    Low: "text-slate-600",
  };

  const activeFilterCount = Object.values(filters).filter(Boolean).length;

  return (
    <div className="p-8 flex gap-6 h-[calc(100vh-4rem)]">
      <div className="flex-1 flex flex-col">
        <div className="flex items-center justify-between mb-6">
          <div>
            <h1 className="text-slate-900 mb-1">Tasks</h1>
            <p className="text-slate-600">Track and manage project deliverables</p>
          </div>
          <div className="flex items-center gap-3">
            <div className="relative">
              <button
                onClick={() => setShowFilterDropdown(!showFilterDropdown)}
                className="flex items-center gap-2 px-3 py-2 border border-slate-200 rounded-lg text-sm text-slate-700 hover:bg-slate-50"
              >
                <Filter size={16} />
                Filter
                {activeFilterCount > 0 && (
                  <span className="ml-1 bg-[#14B8A6] text-white text-xs px-2 py-0.5 rounded-full">
                    {activeFilterCount}
                  </span>
                )}
              </button>
              {showFilterDropdown && (
                <div className="absolute right-0 mt-2 w-80 bg-white rounded-lg border border-slate-200 shadow-lg z-10 p-4">
                  <div className="flex items-center justify-between mb-4">
                    <h3 className="text-slate-900">Filters</h3>
                    <button onClick={clearFilters} className="text-xs text-blue-600 hover:underline">
                      Clear All
                    </button>
                  </div>
                  <div className="space-y-3">
                    <div>
                      <label className="text-xs text-slate-600 mb-1 block">Project</label>
                      <select
                        value={filters.project_id || ""}
                        onChange={(e) => handleFilterChange("project_id", e.target.value)}
                        className="w-full px-3 py-2 border border-slate-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-[#14B8A6]"
                      >
                        <option value="">All Projects</option>
                        {projects.map((project) => (
                          <option key={project.project_id} value={project.project_id}>
                            {project.project_name}
                          </option>
                        ))}
                      </select>
                    </div>
                    <div>
                      <label className="text-xs text-slate-600 mb-1 block">Owner</label>
                      <select
                        value={filters.owner_id || ""}
                        onChange={(e) => handleFilterChange("owner_id", e.target.value)}
                        className="w-full px-3 py-2 border border-slate-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-[#14B8A6]"
                      >
                        <option value="">All Owners</option>
                        {users.map((user) => (
                          <option key={user.person_id} value={user.person_id}>
                            {user.display_name}
                          </option>
                        ))}
                      </select>
                    </div>
                    <div>
                      <label className="text-xs text-slate-600 mb-1 block">Discipline</label>
                      <select
                        value={filters.discipline || ""}
                        onChange={(e) => handleFilterChange("discipline", e.target.value)}
                        className="w-full px-3 py-2 border border-slate-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-[#14B8A6]"
                      >
                        <option value="">All Disciplines</option>
                        {Object.values(DISCIPLINES).map((disc) => (
                          <option key={disc} value={disc}>{disc}</option>
                        ))}
                      </select>
                    </div>
                    <div>
                      <label className="text-xs text-slate-600 mb-1 block">Status</label>
                      <select
                        value={filters.status || ""}
                        onChange={(e) => handleFilterChange("status", e.target.value)}
                        className="w-full px-3 py-2 border border-slate-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-[#14B8A6]"
                      >
                        <option value="">All Statuses</option>
                        {Object.values(STATUSES).map((status) => (
                          <option key={status} value={status}>{status}</option>
                        ))}
                      </select>
                    </div>
                    <div>
                      <label className="text-xs text-slate-600 mb-1 block">Priority</label>
                      <select
                        value={filters.priority || ""}
                        onChange={(e) => handleFilterChange("priority", e.target.value)}
                        className="w-full px-3 py-2 border border-slate-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-[#14B8A6]"
                      >
                        <option value="">All Priorities</option>
                        {Object.values(PRIORITIES).map((priority) => (
                          <option key={priority} value={priority}>{priority}</option>
                        ))}
                      </select>
                    </div>
                  </div>
                </div>
              )}
            </div>
            <div className="flex items-center gap-1 bg-white border border-slate-200 rounded-lg p-1">
              <button
                onClick={() => setView("list")}
                className={`p-2 rounded ${view === "list" ? "bg-slate-100 text-slate-900" : "text-slate-500"}`}
              >
                <List size={16} />
              </button>
              <button
                onClick={() => setView("gantt")}
                className={`p-2 rounded ${view === "gantt" ? "bg-slate-100 text-slate-900" : "text-slate-500"}`}
              >
                <GanttChartIcon size={16} />
              </button>
            </div>
            <button
              onClick={() => setShowAddTaskForm(true)}
              className="flex items-center gap-2 bg-[#14B8A6] text-white px-4 py-2 rounded-lg hover:bg-[#0F9488] transition-colors"
            >
              <Plus size={16} />
              Add New Task
            </button>
          </div>
        </div>

        {view === "list" && (
          <div className="flex-1 bg-white rounded-lg border border-slate-200 shadow-sm overflow-hidden">
            <div className="border-b border-slate-200 bg-slate-50">
              <div className="grid grid-cols-12 gap-4 px-4 py-3 text-xs text-slate-600">
                <div className="col-span-1">Task ID</div>
                <div className="col-span-2">Task Title</div>
                <div className="col-span-1">Owner</div>
                <div className="col-span-1">Discipline</div>
                <div className="col-span-1">Planned Start</div>
                <div className="col-span-1">Due Date</div>
                <div className="col-span-2">Status</div>
                <div className="col-span-1">% Complete</div>
                <div className="col-span-1">Priority</div>
                <div className="col-span-1">Situation</div>
              </div>
            </div>
            <div className="divide-y divide-slate-100 overflow-auto" style={{ maxHeight: "calc(100vh - 20rem)" }}>
              {loading ? (
                <div className="flex items-center justify-center py-12">
                  <div className="text-slate-500">Loading tasks...</div>
                </div>
              ) : tasks.length === 0 ? (
                <div className="flex items-center justify-center py-12">
                  <div className="text-slate-500">No tasks found</div>
                </div>
              ) : (
                tasks.map((task) => (
                  <div
                    key={task.task_id}
                    onClick={() => setSelectedTask(task.task_id)}
                    className={`grid grid-cols-12 gap-4 px-4 py-4 hover:bg-slate-50 cursor-pointer transition-colors ${
                      selectedTask === task.task_id ? "bg-blue-50" : ""
                    }`}
                  >
                    <div className="col-span-1">
                      <div className="text-sm text-slate-900">{task.task_id}</div>
                      <div className="text-xs text-slate-500">{task.project_id}</div>
                    </div>
                    <div className="col-span-2">
                      <div className="text-sm text-slate-900">{task.task_title}</div>
                    </div>
                    <div className="col-span-1 flex items-center gap-2">
                      <div className="w-6 h-6 rounded-full bg-slate-200 flex items-center justify-center text-xs text-slate-700">
                        {getOwnerInitials(getOwnerName(task.owner_id))}
                      </div>
                      <span className="text-sm text-slate-700 truncate">
                        {getOwnerName(task.owner_id).split(" ")[0]}
                      </span>
                    </div>
                    <div className="col-span-1 text-sm text-slate-700">{task.discipline}</div>
                    <div className="col-span-1 text-sm text-slate-700">
                      {new Date(task.planned_start).toLocaleDateString("en-US", { month: "short", day: "numeric" })}
                    </div>
                    <div className="col-span-1 flex items-center gap-2 text-sm text-slate-700">
                      <Clock size={14} className="text-slate-400" />
                      {new Date(task.planned_due).toLocaleDateString("en-US", { month: "short", day: "numeric" })}
                    </div>
                    <div className="col-span-2">
                      <span className={`text-xs px-2 py-1 rounded border ${statusColors[task.status] || "bg-slate-50 text-slate-700 border-slate-200"}`}>
                        {task.status}
                      </span>
                    </div>
                    <div className="col-span-1">
                      <div className="w-full bg-slate-100 rounded-full h-2">
                        <div
                          className="h-2 rounded-full bg-blue-500"
                          style={{ width: `${task.percent_complete}%` }}
                        />
                      </div>
                      <div className="text-xs text-slate-500 mt-1">{task.percent_complete}%</div>
                    </div>
                    <div className="col-span-1 flex items-center gap-1">
                      <AlertCircle size={16} className={priorityColors[task.priority] || "text-slate-600"} />
                      <span className="text-xs text-slate-700">{task.priority}</span>
                    </div>
                    <div className="col-span-1">
                      <span className={`text-xs px-2 py-1 rounded ${situationColors[task.situation] || "bg-slate-50 text-slate-700"}`}>
                        {task.situation}
                      </span>
                    </div>
                  </div>
                ))
              )}
            </div>
          </div>
        )}

        {view === "gantt" && (
          <div className="flex-1 overflow-auto">
            {loading ? (
              <div className="flex items-center justify-center h-full">
                <div className="text-slate-500">Loading tasks...</div>
              </div>
            ) : tasks.length === 0 ? (
              <div className="flex items-center justify-center h-full">
                <div className="text-slate-500">No tasks found</div>
              </div>
            ) : (
              <>
                <div className="mb-4 flex items-center justify-between">
                  <div className="flex items-center gap-4">
                    <label className="flex items-center gap-2 text-sm text-slate-700 cursor-pointer">
                      <input
                        type="checkbox"
                        checked={showCriticalPath}
                        onChange={(e) => setShowCriticalPath(e.target.checked)}
                        className="w-4 h-4 rounded border-slate-300 text-[#14B8A6] focus:ring-[#14B8A6]"
                      />
                      Show Critical Path
                    </label>
                  </div>
                </div>
                <GanttChart
                  tasks={tasks.map((task) => ({
                    id: task.task_id,
                    title: task.task_title,
                    startDate: new Date(task.planned_start),
                    endDate: new Date(task.planned_due),
                    progress: task.percent_complete,
                    status:
                      task.situation === "On Track"
                        ? "on-track"
                        : task.situation === "At Risk"
                        ? "at-risk"
                        : "overdue",
                    isCriticalPath: task.priority === "Critical",
                    dependencies: [],
                    owner: getOwnerName(task.owner_id),
                  }))}
                  showCriticalPath={showCriticalPath}
                  showDependencies={true}
                  showTodayLine={true}
                />
              </>
            )}
          </div>
        )}
      </div>

      {/* Task Detail Panel — fetched from GET /api/tasks/{task_id} */}
      {selectedTask && (
        <div className="w-96 bg-white rounded-lg border border-slate-200 shadow-sm p-6 overflow-auto flex-shrink-0">
          {loadingDetail ? (
            <div className="flex items-center justify-center h-32">
              <div className="text-slate-500 text-sm">Loading...</div>
            </div>
          ) : selectedTaskDetail ? (
            <>
              {/* Header */}
              <div className="flex items-start justify-between mb-6">
                <div>
                  <div className="text-xs text-slate-500 mb-1">{selectedTaskDetail.task_id}</div>
                  <h3 className="text-slate-900">{selectedTaskDetail.task_title}</h3>
                  <div className="text-xs text-slate-400 mt-1">{selectedTaskDetail.project_id}</div>
                </div>
                <button
                  onClick={() => setSelectedTask(null)}
                  className="text-slate-400 hover:text-slate-600 flex-shrink-0 ml-2"
                >
                  <X size={20} />
                </button>
              </div>

              <div className="space-y-5">
                {/* Status */}
                <div>
                  <div className="text-xs text-slate-500 mb-2">Status</div>
                  <span
                    className={`text-xs px-2 py-1 rounded border ${
                      statusColors[selectedTaskDetail.status] ||
                      "bg-slate-50 text-slate-700 border-slate-200"
                    }`}
                  >
                    {selectedTaskDetail.status}
                  </span>
                </div>

                {/* Situation */}
                <div>
                  <div className="text-xs text-slate-500 mb-2">Situation</div>
                  <span
                    className={`text-xs px-2 py-1 rounded ${
                      situationColors[selectedTaskDetail.situation] ||
                      "bg-slate-50 text-slate-700"
                    }`}
                  >
                    {selectedTaskDetail.situation || "Unknown"}
                  </span>
                </div>

                {/* Owner & Discipline */}
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <div className="text-xs text-slate-500 mb-2">Owner</div>
                    <div className="flex items-center gap-2">
                      <div className="w-7 h-7 rounded-full bg-slate-200 flex items-center justify-center text-xs text-slate-700 flex-shrink-0">
                        {getOwnerInitials(selectedTaskDetail.owner_name || selectedTaskDetail.owner_id)}
                      </div>
                      <span className="text-sm text-slate-700 truncate">
                        {selectedTaskDetail.owner_name || selectedTaskDetail.owner_id}
                      </span>
                    </div>
                  </div>
                  <div>
                    <div className="text-xs text-slate-500 mb-2">Discipline</div>
                    <div className="text-sm text-slate-700">{selectedTaskDetail.discipline || "-"}</div>
                  </div>
                </div>

                {/* Priority & % Complete */}
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <div className="text-xs text-slate-500 mb-2">Priority</div>
                    <div className="flex items-center gap-1">
                      <AlertCircle
                        size={14}
                        className={priorityColors[selectedTaskDetail.priority] || "text-slate-600"}
                      />
                      <span className={`text-sm ${priorityColors[selectedTaskDetail.priority] || "text-slate-700"}`}>
                        {selectedTaskDetail.priority || "-"}
                      </span>
                    </div>
                  </div>
                  <div>
                    <div className="text-xs text-slate-500 mb-2">% Complete</div>
                    <div className="flex flex-col gap-1">
                      <div className="w-full bg-slate-100 rounded-full h-2">
                        <div
                          className="h-2 rounded-full bg-blue-500"
                          style={{ width: `${selectedTaskDetail.percent_complete ?? 0}%` }}
                        />
                      </div>
                      <span className="text-sm text-slate-700">
                        {selectedTaskDetail.percent_complete ?? 0}%
                      </span>
                    </div>
                  </div>
                </div>

                {/* Dates */}
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <div className="text-xs text-slate-500 mb-2">Planned Start</div>
                    <div className="text-sm text-slate-700">
                      {selectedTaskDetail.planned_start
                        ? new Date(selectedTaskDetail.planned_start).toLocaleDateString("en-US", {
                            month: "short",
                            day: "numeric",
                            year: "numeric",
                          })
                        : "-"}
                    </div>
                  </div>
                  <div>
                    <div className="text-xs text-slate-500 mb-2">Due Date</div>
                    <div className="text-sm text-slate-700 flex items-center gap-1">
                      <Clock size={13} className="text-slate-400" />
                      {selectedTaskDetail.planned_due
                        ? new Date(selectedTaskDetail.planned_due).toLocaleDateString("en-US", {
                            month: "short",
                            day: "numeric",
                            year: "numeric",
                          })
                        : "-"}
                    </div>
                  </div>
                </div>

                {/* Notes */}
                {selectedTaskDetail.notes && (
                  <div>
                    <div className="text-xs text-slate-500 mb-2">Notes</div>
                    <p className="text-sm text-slate-700 bg-slate-50 rounded-lg p-3 leading-relaxed">
                      {selectedTaskDetail.notes}
                    </p>
                  </div>
                )}

                {/* Dependencies */}
                <div>
                  <div className="text-xs text-slate-500 mb-2 flex items-center gap-1.5">
                    Dependencies
                    {Array.isArray(selectedTaskDetail.dependencies) &&
                      selectedTaskDetail.dependencies.length > 0 && (
                        <span className="bg-slate-100 text-slate-600 text-xs px-1.5 py-0.5 rounded-full">
                          {selectedTaskDetail.dependencies.length}
                        </span>
                      )}
                  </div>
                  {Array.isArray(selectedTaskDetail.dependencies) &&
                  selectedTaskDetail.dependencies.length > 0 ? (
                    <div className="space-y-2">
                      {selectedTaskDetail.dependencies.map((dep) => (
                        <div
                          key={dep.dependency_id}
                          className="flex items-start justify-between p-3 rounded-lg border border-slate-100 bg-slate-50 hover:border-slate-200 transition-colors"
                        >
                          <div className="flex-1 min-w-0">
                            <div className="text-sm text-slate-900 truncate">{dep.task_title}</div>
                            <div className="text-xs text-slate-400 mt-0.5">{dep.task_id}</div>
                          </div>
                          <div className="flex flex-col items-end gap-1 ml-3 flex-shrink-0">
                            <span className="text-xs bg-blue-50 text-blue-700 border border-blue-100 px-1.5 py-0.5 rounded font-medium">
                              {dep.dependency_type}
                            </span>
                            <span className="text-xs text-slate-400 capitalize">{dep.direction}</span>
                          </div>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <div className="text-sm text-slate-400 bg-slate-50 rounded-lg px-3 py-4 text-center">
                      No dependencies
                    </div>
                  )}
                </div>
              </div>
            </>
          ) : (
            <div className="flex flex-col items-center justify-center h-32 gap-2">
              <div className="text-slate-400 text-sm">Failed to load task detail</div>
              <button
                onClick={() => loadTaskDetail(selectedTask)}
                className="text-xs text-blue-600 hover:underline"
              >
                Retry
              </button>
            </div>
          )}
        </div>
      )}

      {showAddTaskForm && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 w-full max-w-md">
            <div className="flex items-center justify-between mb-6">
              <h3 className="text-slate-900">Add New Task</h3>
              <button
                onClick={() => setShowAddTaskForm(false)}
                className="text-slate-400 hover:text-slate-600"
              >
                <X size={20} />
              </button>
            </div>
            <div className="space-y-4">
              <div>
                <label className="text-sm text-slate-700 mb-1 block">Task Title</label>
                <input
                  type="text"
                  value={formData.task_title}
                  onChange={(e) => setFormData({ ...formData, task_title: e.target.value })}
                  className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#14B8A6]"
                  placeholder="Enter task title"
                />
              </div>
              <div>
                <label className="text-sm text-slate-700 mb-1 block">Project</label>
                <select
                  value={formData.project_id}
                  onChange={(e) => setFormData({ ...formData, project_id: e.target.value })}
                  className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#14B8A6]"
                >
                  <option value="">Select Project</option>
                  {projects.map((project) => (
                    <option key={project.project_id} value={project.project_id}>
                      {project.project_name}
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label className="text-sm text-slate-700 mb-1 block">Owner</label>
                <select
                  value={formData.owner_id}
                  onChange={(e) => setFormData({ ...formData, owner_id: e.target.value })}
                  className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#14B8A6]"
                >
                  <option value="">Select Owner</option>
                  {users.map((user) => (
                    <option key={user.person_id} value={user.person_id}>
                      {user.display_name}
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label className="text-sm text-slate-700 mb-1 block">Discipline</label>
                <select
                  value={formData.discipline}
                  onChange={(e) => setFormData({ ...formData, discipline: e.target.value })}
                  className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#14B8A6]"
                >
                  <option value="">Select Discipline</option>
                  {Object.values(DISCIPLINES).map((disc) => (
                    <option key={disc} value={disc}>{disc}</option>
                  ))}
                </select>
              </div>
              <div>
                <label className="text-sm text-slate-700 mb-1 block">Priority</label>
                <select
                  value={formData.priority}
                  onChange={(e) => setFormData({ ...formData, priority: e.target.value })}
                  className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#14B8A6]"
                >
                  <option value="">Select Priority</option>
                  {Object.values(PRIORITIES).map((priority) => (
                    <option key={priority} value={priority}>{priority}</option>
                  ))}
                </select>
              </div>
              <div>
                <label className="text-sm text-slate-700 mb-1 block">Planned Start Date</label>
                <input
                  type="date"
                  value={formData.planned_start}
                  onChange={(e) => setFormData({ ...formData, planned_start: e.target.value })}
                  className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#14B8A6]"
                />
              </div>
              <div>
                <label className="text-sm text-slate-700 mb-1 block">Due Date</label>
                <input
                  type="date"
                  value={formData.planned_due}
                  onChange={(e) => setFormData({ ...formData, planned_due: e.target.value })}
                  className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#14B8A6]"
                />
              </div>
              <div className="flex gap-3 pt-4">
                <button
                  onClick={() => {
                    setShowAddTaskForm(false);
                    setFormData({
                      task_title: "",
                      project_id: "",
                      owner_id: "",
                      discipline: "",
                      priority: "",
                      planned_start: "",
                      planned_due: "",
                    });
                  }}
                  className="flex-1 px-4 py-2 border border-slate-200 rounded-lg text-slate-700 hover:bg-slate-50"
                >
                  Cancel
                </button>
                <button
                  onClick={handleCreateTask}
                  className="flex-1 px-4 py-2 bg-[#14B8A6] text-white rounded-lg hover:bg-[#0F9488]"
                >
                  Create Task
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}