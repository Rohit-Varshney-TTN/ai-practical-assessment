import Divider from "@mui/material/Divider";
import Paper from "@mui/material/Paper";
import Typography from "@mui/material/Typography";
import { useState } from "react";

import { CommentForm } from "@/components/tickets/comments/CommentForm";
import { CommentList } from "@/components/tickets/comments/CommentList";
import {
  CommentFormSkeleton,
  CommentListSkeleton,
} from "@/components/tickets/comments/CommentListSkeleton";
import { RequestErrorAlert } from "@/components/ui/RequestErrorAlert";
import { useComments } from "@/hooks/useComments";
import type { CommentFormValues } from "@/components/tickets/comments/CommentForm";
import { ApiError } from "@/utils/apiError";

type CommentsSectionProps = {
  ticketId: string;
};

export function CommentsSection({ ticketId }: CommentsSectionProps) {
  const { comments, loading, error, submitting, reload, addComment } = useComments(ticketId);
  const [serverError, setServerError] = useState<ApiError | null>(null);

  const handleSubmit = async (values: CommentFormValues) => {
    setServerError(null);

    try {
      await addComment(values.message);
    } catch (error) {
      setServerError(
        error instanceof ApiError
          ? error
          : new ApiError("Unable to add comment.", {
              code: "UNKNOWN_ERROR",
              status: 0,
            }),
      );
      throw error;
    }
  };

  return (
    <Paper variant="outlined" sx={{ p: { xs: 2.5, md: 3 } }}>
      <Typography variant="h6" component="h2" gutterBottom>
        Comments
      </Typography>

      {loading ? <CommentListSkeleton /> : null}

      {!loading && error ? (
        <RequestErrorAlert
          error={error}
          onRetry={reload}
          title="Unable to load comments"
        />
      ) : null}

      {!loading && !error ? <CommentList comments={comments} /> : null}

      <Divider sx={{ my: 3 }} />

      {loading ? (
        <CommentFormSkeleton />
      ) : (
        <CommentForm
          submitting={submitting}
          serverError={serverError}
          onSubmit={handleSubmit}
        />
      )}
    </Paper>
  );
}
