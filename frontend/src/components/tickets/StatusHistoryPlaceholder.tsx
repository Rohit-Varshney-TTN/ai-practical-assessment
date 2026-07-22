import HistoryOutlinedIcon from "@mui/icons-material/HistoryOutlined";
import Alert from "@mui/material/Alert";
import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";

import { ContentCard } from "@/components/common/ContentCard";

/**
 * Placeholder for a future status transition history timeline.
 */
export function StatusHistoryPlaceholder() {
  return (
    <ContentCard>
      <Stack spacing={1.5}>
        <Stack direction="row" spacing={1} sx={{ alignItems: "center" }}>
          <HistoryOutlinedIcon color="action" fontSize="small" aria-hidden />
          <Typography variant="h6" component="h2">
            Status history
          </Typography>
        </Stack>
        <Alert severity="info" variant="outlined">
          Status transition history will be available in a future release.
        </Alert>
      </Stack>
    </ContentCard>
  );
}
