import { useCallback, useEffect, useState } from "react";

import { fetchUsers } from "@/services/users";
import type { UserSummary } from "@/types/user";
import { ApiError } from "@/utils/apiError";

type UseUsersState = {
  data: UserSummary[];
  loading: boolean;
  error: ApiError | null;
};

const initialState: UseUsersState = {
  data: [],
  loading: true,
  error: null,
};

export function useUsers() {
  const [state, setState] = useState<UseUsersState>(initialState);

  const load = useCallback(async () => {
    setState((current) => ({ ...current, loading: true, error: null }));

    try {
      const response = await fetchUsers({ pageSize: 100 });
      setState({ data: response.results, loading: false, error: null });
    } catch (error) {
      setState({
        data: [],
        loading: false,
        error:
          error instanceof ApiError
            ? error
            : new ApiError("Request failed.", {
                code: "UNKNOWN_ERROR",
                status: 0,
              }),
      });
    }
  }, []);

  useEffect(() => {
    void load();
  }, [load]);

  return {
    ...state,
    reload: load,
  };
}
