import Box from "@mui/material/Box";
import Paper from "@mui/material/Paper";
import Typography from "@mui/material/Typography";

import { useDocumentTitle } from "@/hooks/useDocumentTitle";

export function HomePage() {
  useDocumentTitle("Home");

  return (
    <Paper
      elevation={0}
      sx={{
        p: { xs: 3, md: 4 },
        border: 1,
        borderColor: "divider",
      }}
    >
      <Typography variant="h4" component="h1" gutterBottom>
        Application shell ready
      </Typography>
      <Typography variant="body1" color="text.secondary" sx={{ mb: 2 }}>
        The frontend foundation is initialized with routing, layouts, Material UI,
        and a shared HTTP client. Business pages and API integration will be added
        in later milestones.
      </Typography>
      <Box
        component="ul"
        sx={{
          m: 0,
          pl: 3,
          color: "text.secondary",
          "& li": { mb: 0.5 },
        }}
      >
        <li>React Router with lazy-loaded pages</li>
        <li>App and auth layout shells</li>
        <li>Axios client placeholder in services/</li>
        <li>Theme mode context with light/dark support</li>
      </Box>
    </Paper>
  );
}

export default HomePage;
