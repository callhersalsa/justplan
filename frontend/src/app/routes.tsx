import { createBrowserRouter } from "react-router";
import { Layout } from "./components/Layout";
import { Dashboard } from "./pages/Dashboard";
import { Projects } from "./pages/Projects";
import { Tasks } from "./pages/Tasks";
import { Approval } from "./pages/Approval";
import { AgentChat } from "./pages/AgentChat";
import { DataSources } from "./pages/DataSources";
import { People } from "./pages/People";

export const router = createBrowserRouter([
  {
    path: "/",
    Component: Layout,
    children: [
      { index: true, Component: Dashboard },
      { path: "agent-chat", Component: AgentChat },
      { path: "projects", Component: Projects },
      { path: "tasks", Component: Tasks },
      { path: "approval", Component: Approval },
      { path: "data-sources", Component: DataSources },
      { path: "people", Component: People },
    ],
  },
]);
