import type { Comment } from "@/types/comment";

export function sortCommentsChronologically(comments: Comment[]): Comment[] {
  return [...comments].sort(
    (left, right) => new Date(left.created_at).getTime() - new Date(right.created_at).getTime(),
  );
}
