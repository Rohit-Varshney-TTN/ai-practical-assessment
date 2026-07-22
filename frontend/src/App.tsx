import { Suspense } from "react";
import { RouterProvider } from "react-router-dom";

import { ErrorBoundary } from "@/components/ui/ErrorBoundary";
import { LoadingFallback } from "@/components/ui/LoadingFallback";
import { router } from "@/routes";

export default function App() {
  return (
    <ErrorBoundary>
      <Suspense fallback={<LoadingFallback />}>
        <RouterProvider router={router} />
      </Suspense>
    </ErrorBoundary>
  );
}
