import { useState, useMemo } from "react";
import { AlertCircle } from "lucide-react";

interface Task {
  id: string;
  title: string;
  startDate: Date;
  endDate: Date;
  progress: number;
  status: "on-track" | "at-risk" | "overdue";
  isCriticalPath?: boolean;
  dependencies?: string[];
  owner?: string;
}

interface GanttChartProps {
  tasks: Task[];
  showCriticalPath?: boolean;
  showDependencies?: boolean;
  showTodayLine?: boolean;
  compact?: boolean;
  proposedChanges?: {
    taskId: string;
    newEndDate: Date;
    affectedTasks?: string[];
  };
}

export function GanttChart({
  tasks,
  showCriticalPath = true,
  showDependencies = true,
  showTodayLine = true,
  compact = false,
  proposedChanges,
}: GanttChartProps) {
  const today = new Date();

  const { minDate, maxDate, totalDays } = useMemo(() => {
    const allDates = tasks.flatMap((t) => [t.startDate, t.endDate]);

    if (proposedChanges) {
      allDates.push(proposedChanges.newEndDate);
    }

    const min = new Date(Math.min(...allDates.map((d) => d.getTime())));
    const max = new Date(Math.max(...allDates.map((d) => d.getTime())));

    const days = Math.ceil((max.getTime() - min.getTime()) / (1000 * 60 * 60 * 24)) + 1;

    return { minDate: min, maxDate: max, totalDays: days };
  }, [tasks, proposedChanges]);

  const getPositionAndWidth = (startDate: Date, endDate: Date) => {
    const start = Math.max(0, Math.ceil((startDate.getTime() - minDate.getTime()) / (1000 * 60 * 60 * 24)));
    const end = Math.ceil((endDate.getTime() - minDate.getTime()) / (1000 * 60 * 60 * 24));
    const width = Math.max(1, end - start);

    return {
      left: `${(start / totalDays) * 100}%`,
      width: `${(width / totalDays) * 100}%`,
    };
  };

  const getTodayPosition = () => {
    const todayPos = Math.ceil((today.getTime() - minDate.getTime()) / (1000 * 60 * 60 * 24));
    return `${(todayPos / totalDays) * 100}%`;
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case "on-track":
        return "bg-blue-500";
      case "at-risk":
        return "bg-amber-500";
      case "overdue":
        return "bg-red-500";
      default:
        return "bg-slate-400";
    }
  };

  const formatDate = (date: Date) => {
    return date.toLocaleDateString("en-US", { month: "short", day: "numeric" });
  };

  const generateMonthHeaders = () => {
    const headers = [];
    const current = new Date(minDate);

    while (current <= maxDate) {
      const monthStart = new Date(current);
      const monthEnd = new Date(current.getFullYear(), current.getMonth() + 1, 0);
      const displayEnd = monthEnd > maxDate ? maxDate : monthEnd;

      const position = getPositionAndWidth(monthStart, displayEnd);

      headers.push({
        month: current.toLocaleDateString("en-US", { month: "short", year: "numeric" }),
        position,
      });

      current.setMonth(current.getMonth() + 1);
      current.setDate(1);
    }

    return headers;
  };

  return (
    <div className={`bg-white rounded-lg border border-slate-200 ${compact ? "p-3" : "p-6"}`}>
      {!compact && (
        <div className="mb-4 flex items-center justify-between">
          <h3 className="text-slate-900">Project Timeline</h3>
          <div className="flex items-center gap-4 text-sm">
            <div className="flex items-center gap-2">
              <div className="w-3 h-3 rounded bg-blue-500" />
              <span className="text-slate-600">On Track</span>
            </div>
            <div className="flex items-center gap-2">
              <div className="w-3 h-3 rounded bg-amber-500" />
              <span className="text-slate-600">At Risk</span>
            </div>
            <div className="flex items-center gap-2">
              <div className="w-3 h-3 rounded bg-red-500" />
              <span className="text-slate-600">Overdue</span>
            </div>
          </div>
        </div>
      )}

      <div className="overflow-x-auto relative">
        <div style={{ minWidth: compact ? "600px" : "800px" }}>
          {/* Month Headers */}
          <div className="relative h-8 border-b border-slate-200 mb-2">
            {generateMonthHeaders().map((header, idx) => (
              <div
                key={idx}
                className="absolute top-0 h-full flex items-center justify-center text-xs text-slate-600 border-l border-slate-200"
                style={{ left: header.position.left, width: header.position.width }}
              >
                {header.month}
              </div>
            ))}
          </div>

          {/* Tasks */}
          <div className="space-y-2">
            {tasks.map((task) => {
              const position = getPositionAndWidth(task.startDate, task.endDate);
              const isAffected = proposedChanges?.affectedTasks?.includes(task.id);
              const isChanged = proposedChanges?.taskId === task.id;

              return (
                <div key={task.id} className={compact ? "mb-1" : "mb-3"}>
                  <div className="flex items-center gap-3">
                    <div className={`${compact ? "w-32" : "w-48"} flex-shrink-0`}>
                      <div className={`${compact ? "text-xs" : "text-sm"} text-slate-900 truncate`}>
                        {task.title}
                      </div>
                      {!compact && task.owner && (
                        <div className="text-xs text-slate-500">{task.owner}</div>
                      )}
                    </div>

                    <div className="flex-1 relative" style={{ height: compact ? "32px" : "48px" }}>
                      {/* Grid Lines */}
                      <div className="absolute inset-0 flex">
                        {generateMonthHeaders().map((header, idx) => (
                          <div
                            key={idx}
                            className="border-l border-slate-100"
                            style={{ left: header.position.left, position: "absolute", height: "100%" }}
                          />
                        ))}
                      </div>

                      {/* Current Task Bar */}
                      <div
                        className={`absolute top-1/2 -translate-y-1/2 ${compact ? "h-6" : "h-8"} rounded ${
                          showCriticalPath && task.isCriticalPath ? "ring-2 ring-red-500 ring-offset-1" : ""
                        } ${getStatusColor(task.status)} transition-all ${
                          isAffected ? "opacity-50" : ""
                        }`}
                        style={position}
                      >
                        {/* Progress Bar */}
                        <div
                          className="h-full bg-white/30 rounded-l"
                          style={{ width: `${task.progress}%` }}
                        />

                        {/* Task Info */}
                        <div className="absolute inset-0 flex items-center justify-between px-2">
                          <span className={`${compact ? "text-xs" : "text-sm"} text-white font-medium truncate`}>
                            {task.progress}%
                          </span>
                          {!compact && (
                            <span className="text-xs text-white opacity-80">
                              {formatDate(task.startDate)} - {formatDate(task.endDate)}
                            </span>
                          )}
                        </div>

                        {isAffected && (
                          <div className="absolute -top-1 -right-1">
                            <AlertCircle size={14} className="text-amber-500 bg-white rounded-full" />
                          </div>
                        )}
                      </div>

                      {/* Proposed Change Bar */}
                      {isChanged && proposedChanges && (
                        <div
                          className={`absolute top-1/2 translate-y-2 ${compact ? "h-6" : "h-8"} rounded border-2 border-dashed border-amber-500 bg-amber-100`}
                          style={getPositionAndWidth(task.startDate, proposedChanges.newEndDate)}
                        >
                          <div className="absolute inset-0 flex items-center justify-end px-2">
                            <span className={`${compact ? "text-xs" : "text-sm"} text-amber-700 font-medium`}>
                              Proposed
                            </span>
                          </div>
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              );
            })}
          </div>

          {/* Today's Line */}
          {showTodayLine && today >= minDate && today <= maxDate && (
            <div
              className="absolute top-0 bottom-0 w-0.5 bg-red-600 z-10"
              style={{ left: getTodayPosition() }}
            >
              <div className="absolute -top-6 left-1/2 -translate-x-1/2 bg-red-600 text-white text-xs px-2 py-1 rounded whitespace-nowrap">
                Today
              </div>
            </div>
          )}
        </div>
      </div>

      {proposedChanges && !compact && (
        <div className="mt-4 p-4 bg-amber-50 border border-amber-200 rounded-lg">
          <div className="flex items-center justify-between">
            <div>
              <div className="text-sm text-slate-900 font-medium mb-1">Impact Summary</div>
              <div className="text-sm text-slate-600">
                {proposedChanges.affectedTasks?.length || 0} dependent tasks will be affected
              </div>
            </div>
            <div className="text-right">
              <div className="text-xs text-slate-500 mb-1">Project End Date</div>
              <div className="flex items-center gap-3">
                <span className="text-sm text-slate-700 line-through">
                  {formatDate(maxDate)}
                </span>
                <span className="text-sm text-amber-700 font-medium">
                  {formatDate(proposedChanges.newEndDate)}
                </span>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
