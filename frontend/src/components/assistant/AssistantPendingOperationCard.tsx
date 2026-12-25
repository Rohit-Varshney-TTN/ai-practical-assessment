import Alert from "@mui/material/Alert";
import AlertTitle from "@mui/material/AlertTitle";
import Button from "@mui/material/Button";
import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";

import type { AssistantPendingOperation } from "@/types/assistant";

type AssistantPendingOperationCardProps = {
  pending: AssistantPendingOperation;
  loading: boolean;
  onApprove: () => void;
  onReject: () => void;
};

export function AssistantPendingOperationCard({
  pending,
  loading,
  onApprove,
  onReject,
}: AssistantPendingOperationCardProps) {
  return (
    <Alert severity="warning" sx={{ borderRadius: 2 }} role="region" aria-live="polite">
      <AlertTitle>Confirmation required</AlertTitle>
      <Typography variant="body2" sx={{ whiteSpace: "pre-wrap" }}>
        {pending.summary ?? "A ticket change is waiting for your approval."}
      </Typography>
      <Typography variant="caption" color="text.secondary" display="block" sx={{ mt: 0.5 }}>
        Approve to apply this change, or reject to cancel.
      </Typography>
      <Stack direction="row" spacing={1} sx={{ mt: 1.5 }}>
        <Button
          variant="contained"
          size="small"
          disabled={loading}
          onClick={onApprove}
          aria-label="Approve pending ticket operation"
        >
          Approve
        </Button>
        <Button
          variant="outlined"
          size="small"
          color="inherit"
          disabled={loading}
          onClick={onReject}
          aria-label="Reject pending ticket operation"
        >
          Reject
        </Button>
      </Stack>
    </Alert>
  );
}