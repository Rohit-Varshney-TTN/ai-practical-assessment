import Box from "@mui/material/Box";
import Divider from "@mui/material/Divider";
import { useState } from "react";

import { ThemedContentPanel } from "@/components/common/ThemedContentPanel";
import { CommentForm } from "@/components/tickets/comments/CommentForm";
import { CommentList } from "@/components/tickets/comments/CommentList";
import {
  CommentFormSkeleton,
  CommentListSkeleton,
} from "@/components/tickets/comments/CommentListSkeleton";
import { FeedbackAlert } from "@/components/ui/FeedbackAlert";
import { RequestErrorAlert } from "@/components/ui/RequestErrorAlert";
import { useComments } from "@/hooks/useComments";
import type { CommentFormValues } from "@/components/tickets/comments/CommentForm";
import { toApiError } from "@/utils/apiError";

type CommentsSectionProps = {
  ticketId: string;
};

export function CommentsSection({ ticketId }: CommentsSectionProps) {
  const { comments, loading, error, submitting, reload, addComment } = useComments(ticketId);
  const [serverError, setServerError] = useState<ReturnType<typeof toApiError> | null>(null);
  const [successMessage, setSuccessMessage] = useState<string | null>(null);

  const handleSubmit = async (values: CommentFormValues) => {
    setServerError(null);
    setSuccessMessage(null);

    try {
      await addComment(values.message);
      setSuccessMessage("Comment posted successfully.");
    } catch (error) {
      setServerError(toApiError(error, "Unable to add comment."));
      throw error;
    }
  };

  return (
    <ThemedContentPanel
      title="Comments"
      subtitle="Team discussion on this ticket"
    >
      <Box aria-busy={loading} aria-label="Comments">
      {successMessage ? (
        <FeedbackAlert
          severity="success"
          message={successMessage}
          onClose={() => setSuccessMessage(null)}
          sx={{ mb: 2 }}
        />
      ) : null}

      {loading ? <CommentListSkeleton /> : null}

      {!loading && error ? (
        <RequestErrorAlert
          error={error}
          onRetry={reload}
          title="Unable to load comments"
        />
      ) : null}

      {!loading && !error ? <CommentList comments={comments} /> : null}

      <Divider sx={{ my: 2 }} />

      {loading ? (
        <CommentFormSkeleton />
      ) : (
        <CommentForm
          submitting={submitting}
          serverError={serverError}
          onSubmit={handleSubmit}
        />
      )}
      </Box>
    </ThemedContentPanel>
  );
}
