import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";

import type { Comment } from "@/types/comment";
import { formatDateTime, formatUserName } from "@/utils/format";

type CommentItemProps = {
  comment: Comment;
};

export function CommentItem({ comment }: CommentItemProps) {
  return (
    <Stack spacing={0.75}>
      <Stack
        direction={{ xs: "column", sm: "row" }}
        spacing={1}
        sx={{ justifyContent: "space-between", alignItems: { sm: "center" } }}
      >
        <Typography variant="subtitle2">{formatUserName(comment.created_by)}</Typography>
        <Typography variant="caption" color="text.secondary">
          {formatDateTime(comment.created_at)}
        </Typography>
      </Stack>
      <Typography variant="body2" sx={{ whiteSpace: "pre-wrap" }}>
        {comment.message}
      </Typography>
    </Stack>
  );
}
