import Divider from "@mui/material/Divider";
import Skeleton from "@mui/material/Skeleton";
import Stack from "@mui/material/Stack";

export function CommentListSkeleton() {
  return (
    <Stack spacing={2}>
      {Array.from({ length: 2 }, (_, index) => (
        <Stack key={index} spacing={1}>
          <Stack direction="row" spacing={2} sx={{ justifyContent: "space-between" }}>
            <Skeleton variant="text" width="30%" />
            <Skeleton variant="text" width="20%" />
          </Stack>
          <Skeleton variant="rounded" height={48} />
        </Stack>
      ))}
    </Stack>
  );
}

export function CommentFormSkeleton() {
  return (
    <Stack spacing={1.5} sx={{ mt: 3 }}>
      <Divider />
      <Skeleton variant="rounded" height={96} />
      <Skeleton variant="rounded" width={120} height={36} sx={{ alignSelf: "flex-end" }} />
    </Stack>
  );
}
