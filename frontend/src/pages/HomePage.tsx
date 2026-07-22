import Button from "@mui/material/Button";
import Stack from "@mui/material/Stack";

import { PageHeader } from "@/components/common/PageHeader";
import { PlaceholderPanel } from "@/components/common/PlaceholderPanel";
import { useDocumentTitle } from "@/hooks/useDocumentTitle";
import { paths } from "@/routes/paths";
import { Link as RouterLink } from "react-router-dom";

export function HomePage() {
  useDocumentTitle("Home");

  return (
    <Stack spacing={3}>
      <PageHeader
        title="Support tickets"
        subtitle="Manage internal support requests in one place."
        action={
          <Button component={RouterLink} to={paths.tickets} variant="contained">
            View tickets
          </Button>
        }
      />

      <PlaceholderPanel
        title="Welcome"
        description="Use the ticket list to browse, search, and manage support requests."
      >
        <Stack component="ul" spacing={0.75} sx={{ m: 0, pl: 3, color: "text.secondary" }}>
          <li>Create and assign tickets to team members</li>
          <li>Track status from open through resolution</li>
          <li>Search, filter, and export your tickets</li>
          <li>Collaborate with comments on each ticket</li>
        </Stack>
      </PlaceholderPanel>
    </Stack>
  );
}

export default HomePage;
