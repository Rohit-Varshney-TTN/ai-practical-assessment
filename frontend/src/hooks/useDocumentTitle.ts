import { useEffect } from "react";

import { appEnv } from "@/utils/env";

export function useDocumentTitle(title?: string): void {
  useEffect(() => {
    document.title = title ? `${title} | ${appEnv.appName}` : appEnv.appName;

    return () => {
      document.title = appEnv.appName;
    };
  }, [title]);
}
