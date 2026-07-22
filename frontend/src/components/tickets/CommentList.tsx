import Divider from "@mui/material/Divider";
import Paper from "@mui/material/Paper";
import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";

import type { Comment } from "@/types/comment";
import { formatDateTime, formatUserName } from "@/utils/format";

type CommentListProps = {
  comments: Comment[];
};

function CommentItem({ comment }: { comment: Comment }) {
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

export function CommentList({ comments }: CommentListProps) {
  return (
    <Paper variant="outlined" sx={{ p: { xs: 2.5, md: 3 } }}>
      <Typography variant="h6" component="h2" gutterBottom>
        Comments
      </Typography>

      {comments.length === 0 ? (
        <Typography variant="body2" color="text.secondary">
          No comments yet. Collaboration will be enabled in a later milestone.
        </Typography>
      ) : (
        <Stack divider={<Divider flexItem />} spacing={2}>
          {comments.map((comment) => (
            <CommentItem key={comment.id} comment={comment} />
          ))}
        </Stack>
      )}
    </Paper>
  );
}
