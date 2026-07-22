import Box from "@mui/material/Box";
import Typography from "@mui/material/Typography";

import { PlaceholderPanel } from "@/components/common/PlaceholderPanel";
import { useDocumentTitle } from "@/hooks/useDocumentTitle";
import { appEnv } from "@/utils/env";

export function HomePage() {
  useDocumentTitle("Home");

  return (
    <PlaceholderPanel
      title="Welcome"
      description="The application shell is ready. Business features will be added in upcoming milestones."
    >
      <Box
        component="ul"
        sx={{
          m: 0,
          pl: 3,
          color: "text.secondary",
          "& li": { mb: 0.75 },
        }}
      >
        <li>React Router with lazy-loaded routes</li>
        <li>Material UI theme with light and dark mode</li>
        <li>Axios HTTP client configured via environment variables</li>
        <li>Global layout, navigation, and error boundary</li>
      </Box>
      <Typography variant="caption" color="text.secondary" sx={{ display: "block", mt: 2 }}>
        API base URL: {appEnv.apiBaseUrl}
      </Typography>
    </PlaceholderPanel>
  );
}

export default HomePage;
