import { Navigate, Outlet, useLocation } from "react-router-dom";

import { LoadingFallback } from "@/components/ui/LoadingFallback";
import { useAuth } from "@/context/AuthContext";
import { paths } from "@/routes/paths";

/**
 * Route guard that redirects unauthenticated users to the login page.
 */
export function ProtectedRoute() {
  const { isAuthenticated, isBootstrapping } = useAuth();
  const location = useLocation();

  if (isBootstrapping) {
    return <LoadingFallback />;
  }

  if (!isAuthenticated) {
    return <Navigate to={paths.login} replace state={{ from: location }} />;
  }

  return <Outlet />;
}
