import { lazy } from "react";
import { createBrowserRouter } from "react-router-dom";

import { ProtectedRoute } from "@/components/routes/ProtectedRoute";
import { AppLayout } from "@/layouts/AppLayout";
import { AuthLayout } from "@/layouts/AuthLayout";
import { paths } from "@/routes/paths";

const DashboardPage = lazy(() => import("@/pages/DashboardPage"));
const LoginPage = lazy(() => import("@/pages/LoginPage"));
const TicketListPage = lazy(() => import("@/pages/TicketListPage"));
const TicketCreatePage = lazy(() => import("@/pages/TicketCreatePage"));
const TicketEditPage = lazy(() => import("@/pages/TicketEditPage"));
const TicketDetailPage = lazy(() => import("@/pages/TicketDetailPage"));
const NotFoundPage = lazy(() => import("@/pages/NotFoundPage"));

export const router = createBrowserRouter([
  {
    path: paths.login,
    element: <AuthLayout />,
    children: [
      {
        index: true,
        element: <LoginPage />,
      },
    ],
  },
  {
    element: <ProtectedRoute />,
    children: [
      {
        path: paths.home,
        element: <AppLayout />,
        children: [
          {
            index: true,
            element: <DashboardPage />,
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
    ],
  },
]);
