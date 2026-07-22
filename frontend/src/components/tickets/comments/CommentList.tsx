import Divider from "@mui/material/Divider";
import Stack from "@mui/material/Stack";

import { CommentEmptyState } from "@/components/tickets/comments/CommentEmptyState";
import { CommentItem } from "@/components/tickets/comments/CommentItem";
import type { Comment } from "@/types/comment";

type CommentListProps = {
  comments: Comment[];
};

export function CommentList({ comments }: CommentListProps) {
  if (comments.length === 0) {
    return <CommentEmptyState />;
  }

  return (
    <Stack divider={<Divider flexItem />} spacing={2}>
      {comments.map((comment) => (
        <CommentItem key={comment.id} comment={comment} />
      ))}
    </Stack>
  );
}
