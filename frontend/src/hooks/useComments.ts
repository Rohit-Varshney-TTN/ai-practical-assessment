import { useCallback, useEffect, useState } from "react";

import { createComment, fetchComments } from "@/services/comments";
import type { Comment } from "@/types/comment";
import { ApiError } from "@/utils/apiError";
import { sortCommentsChronologically } from "@/utils/comments";

type UseCommentsState = {
  comments: Comment[];
  loading: boolean;
  error: ApiError | null;
  submitting: boolean;
};

const initialState: UseCommentsState = {
  comments: [],
  loading: true,
  error: null,
  submitting: false,
};

export function useComments(ticketId: string | undefined) {
  const [state, setState] = useState<UseCommentsState>(initialState);

  const load = useCallback(async () => {
    if (!ticketId) {
      setState({
        comments: [],
        loading: false,
        error: new ApiError("Ticket ID is required.", {
          code: "VALIDATION_ERROR",
          status: 400,
        }),
        submitting: false,
      });
      return;
    }

    setState((current) => ({ ...current, loading: true, error: null }));

    try {
      const response = await fetchComments(ticketId);
      setState((current) => ({
        ...current,
        comments: sortCommentsChronologically(response.results),
        loading: false,
        error: null,
      }));
    } catch (error) {
      setState((current) => ({
        ...current,
        comments: [],
        loading: false,
        error:
          error instanceof ApiError
            ? error
            : new ApiError("Unable to load comments.", {
                code: "UNKNOWN_ERROR",
                status: 0,
              }),
      }));
    }
  }, [ticketId]);

  useEffect(() => {
    void load();
  }, [load]);

  const addComment = useCallback(
    async (message: string) => {
      if (!ticketId) {
        throw new ApiError("Ticket ID is required.", {
          code: "VALIDATION_ERROR",
          status: 400,
        });
      }

      setState((current) => ({ ...current, submitting: true }));

      try {
        const created = await createComment(ticketId, { message: message.trim() });
        setState((current) => ({
          ...current,
          comments: sortCommentsChronologically([...current.comments, created]),
          submitting: false,
        }));
      } catch (error) {
        setState((current) => ({ ...current, submitting: false }));
        throw error instanceof ApiError
          ? error
          : new ApiError("Unable to add comment.", {
              code: "UNKNOWN_ERROR",
              status: 0,
            });
      }
    },
    [ticketId],
  );

  return {
    ...state,
    reload: load,
    addComment,
  };
}
