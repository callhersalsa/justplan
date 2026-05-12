import { useState } from "react";
import { Outlet, NavLink } from "react-router";
import { LayoutDashboard, FolderKanban, CheckSquare, CheckCircle, MessageSquare, Users, ChevronLeft, ChevronRight, Database } from "lucide-react";

export function Layout() {
  const [isSidebarCollapsed, setIsSidebarCollapsed] = useState(false);

  const navItems = [
    { path: "/", label: "Dashboard", icon: LayoutDashboard, exact: true },
    { path: "/agent-chat", label: "Agent Chat", icon: MessageSquare },
    { path: "/projects", label: "Projects", icon: FolderKanban },
    { path: "/tasks", label: "Tasks", icon: CheckSquare },
    { path: "/approval", label: "Approval", icon: CheckCircle, badge: 3 },
    { path: "/data-sources", label: "Data Sources", icon: Database },
    { path: "/people", label: "People", icon: Users },
  ];

  return (
    <div className="flex h-screen bg-background">
      <aside className={`${isSidebarCollapsed ? 'w-20' : 'w-64'} bg-[#0F172A] text-white flex flex-col fixed h-full transition-all duration-300`}>
        <div className="p-6 border-b border-[#1E293B] flex items-center justify-between">
          {!isSidebarCollapsed && (
            <div>
              <h1 className="text-white tracking-tight">ProjectAI</h1>
              <p className="text-xs text-slate-400 mt-1">Infrastructure Management</p>
            </div>
          )}
          <button
            onClick={() => setIsSidebarCollapsed(!isSidebarCollapsed)}
            className="p-2 hover:bg-[#1E293B] rounded-lg transition-colors ml-auto"
            title={isSidebarCollapsed ? "Expand sidebar" : "Collapse sidebar"}
          >
            {isSidebarCollapsed ? <ChevronRight size={20} /> : <ChevronLeft size={20} />}
          </button>
        </div>

        <nav className="flex-1 p-4">
          {navItems.map((item) => (
            <NavLink
              key={item.path}
              to={item.path}
              end={item.exact}
              className={({ isActive }) =>
                `flex items-center gap-3 px-4 py-3 rounded-lg mb-1 transition-colors relative ${
                  isActive
                    ? "bg-[#14B8A6] text-white"
                    : "text-slate-300 hover:bg-[#1E293B] hover:text-white"
                }`
              }
              title={isSidebarCollapsed ? item.label : undefined}
            >
              <item.icon size={20} />
              {!isSidebarCollapsed && <span>{item.label}</span>}
              {item.badge && !isSidebarCollapsed && (
                <span className="ml-auto bg-red-500 text-white text-xs px-2 py-0.5 rounded-full">
                  {item.badge}
                </span>
              )}
              {item.badge && isSidebarCollapsed && (
                <span className="absolute -top-1 -right-1 bg-red-500 text-white text-xs w-5 h-5 flex items-center justify-center rounded-full">
                  {item.badge}
                </span>
              )}
            </NavLink>
          ))}
        </nav>

        {!isSidebarCollapsed && (
          <div className="p-4 border-t border-[#1E293B]">
            <div className="flex items-center gap-3 px-4 py-3">
              <div className="w-8 h-8 rounded-full bg-[#14B8A6] flex items-center justify-center text-sm">
                SJ
              </div>
              <div className="flex-1">
                <div className="text-sm text-white">Sarah Johnson</div>
                <div className="text-xs text-slate-400">Project Manager</div>
              </div>
            </div>
          </div>
        )}
      </aside>

      <main className={`flex-1 ${isSidebarCollapsed ? 'ml-20' : 'ml-64'} overflow-auto transition-all duration-300`}>
        <Outlet />
      </main>
    </div>
  );
}
