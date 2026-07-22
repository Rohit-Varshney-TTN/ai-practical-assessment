import Paper from "@mui/material/Paper";
import Skeleton from "@mui/material/Skeleton";
import Stack from "@mui/material/Stack";
import Box from "@mui/material/Box";

export function TicketDetailSkeleton() {
  return (
    <Stack spacing={3}>
      <Skeleton variant="text" width="60%" height={48} />
      <Paper variant="outlined" sx={{ p: 3 }}>
        <Stack spacing={2}>
          <Skeleton variant="text" width="30%" />
          <Skeleton variant="rounded" height={120} />
          <Box
            sx={{
              display: "grid",
              gap: 2,
              gridTemplateColumns: {
                xs: "1fr",
                sm: "repeat(2, 1fr)",
                md: "repeat(3, 1fr)",
              },
            }}
          >
            {Array.from({ length: 6 }, (_, index) => (
              <Stack key={index} spacing={1}>
                <Skeleton variant="text" width="40%" />
                <Skeleton variant="text" width="70%" />
              </Stack>
            ))}
          </Box>
        </Stack>
      </Paper>
      <Paper variant="outlined" sx={{ p: 3 }}>
        <Skeleton variant="text" width="25%" />
        <Skeleton variant="rounded" height={80} sx={{ mt: 2 }} />
      </Paper>
    </Stack>
  );
}
