import Button from "@mui/material/Button";
import Stack from "@mui/material/Stack";
import { Link as RouterLink } from "react-router-dom";

import { PlaceholderPanel } from "@/components/common/PlaceholderPanel";
import { useDocumentTitle } from "@/hooks/useDocumentTitle";
import { paths } from "@/routes/paths";

export function NotFoundPage() {
  useDocumentTitle("Page not found");

  return (
    <Stack spacing={3}>
      <PlaceholderPanel
        title="Page not found"
        description="The page you are looking for does not exist or may have been moved."
      >
        <Stack direction={{ xs: "column", sm: "row" }} spacing={1.5}>
          <Button component={RouterLink} to={paths.home} variant="contained">
            Back to home
          </Button>
          <Button component={RouterLink} to={paths.tickets} variant="outlined">
            View tickets
          </Button>
        </Stack>
      </PlaceholderPanel>
    </Stack>
  );
}

export default NotFoundPage;
