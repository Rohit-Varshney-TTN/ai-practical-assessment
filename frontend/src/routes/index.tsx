import { lazy } from "react";
import { createBrowserRouter } from "react-router-dom";

import { AppLayout } from "@/layouts/AppLayout";
import { paths } from "@/routes/paths";

const HomePage = lazy(() => import("@/pages/HomePage"));
const TicketListPage = lazy(() => import("@/pages/TicketListPage"));
const TicketCreatePage = lazy(() => import("@/pages/TicketCreatePage"));
const TicketEditPage = lazy(() => import("@/pages/TicketEditPage"));
const TicketDetailPage = lazy(() => import("@/pages/TicketDetailPage"));
const NotFoundPage = lazy(() => import("@/pages/NotFoundPage"));

export const router = createBrowserRouter([
  {
    path: paths.home,
    element: <AppLayout />,
    children: [
      {
        index: true,
        element: <HomePage />,
      },
      {
        path: "tickets",
        children: [
          {
            index: true,
            element: <TicketListPage />,
          },
          {
            path: "new",
            element: <TicketCreatePage />,
          },
          {
            path: ":ticketId/edit",
            element: <TicketEditPage />,
          },
          {
            path: ":ticketId",
            element: <TicketDetailPage />,
          },
        ],
      },
      {
        path: "*",
        element: <NotFoundPage />,
      },
    ],
  },
]);
