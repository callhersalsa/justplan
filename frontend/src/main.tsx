import { createRoot } from "react-dom/client";
import App from "./app/App.tsx";
import "./styles/index.css";

import {
  QueryClient,
  QueryClientProvider,
} from "@tanstack/react-query";

// ======================================================
// REACT QUERY CLIENT
// ======================================================

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      // cache data for 5 mins
      staleTime: 1000 * 60 * 5,

      // auto refresh when browser refocus
      refetchOnWindowFocus: true,

      // background refresh every 30 sec
      refetchInterval: 30000,

      // retry failed requests
      retry: 2,
    },
  },
});

// ======================================================
// APP
// ======================================================

createRoot(document.getElementById("root")!).render(
  <QueryClientProvider client={queryClient}>
    <App />
  </QueryClientProvider>
);