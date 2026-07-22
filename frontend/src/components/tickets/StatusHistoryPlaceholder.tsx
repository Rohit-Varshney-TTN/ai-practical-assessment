import HistoryOutlinedIcon from "@mui/icons-material/HistoryOutlined";
import Alert from "@mui/material/Alert";
import Paper from "@mui/material/Paper";
import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";

/**
 * Placeholder for a future status transition history timeline.
 */
export function StatusHistoryPlaceholder() {
  return (
    <Paper variant="outlined" sx={{ p: { xs: 2.5, md: 3 } }}>
      <Stack spacing={1.5}>
        <Stack direction="row" spacing={1} sx={{ alignItems: "center" }}>
          <HistoryOutlinedIcon color="action" fontSize="small" />
          <Typography variant="h6" component="h2">
            Status history
          </Typography>
        </Stack>
        <Alert severity="info" variant="outlined">
          Status transition history will be available in a future release.
        </Alert>
      </Stack>
    </Paper>
  );
}
