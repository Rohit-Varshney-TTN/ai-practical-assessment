import { useCallback } from "react";
import { useLocation, useNavigate } from "react-router-dom";

import type { PageLocationState, PageNotice } from "@/types/ui";

export function usePageNotice(): {
  notice: PageNotice | undefined;
  clearNotice: () => void;
} {
  const location = useLocation();
  const navigate = useNavigate();
  const state = location.state as PageLocationState | null;
  const notice = state?.pageNotice;

  const clearNotice = useCallback(() => {
    if (!notice) {
      return;
    }

    navigate(
      { pathname: location.pathname, search: location.search },
      { replace: true, state: {} },
    );
  }, [location.pathname, location.search, navigate, notice]);

  return { notice, clearNotice };
}
