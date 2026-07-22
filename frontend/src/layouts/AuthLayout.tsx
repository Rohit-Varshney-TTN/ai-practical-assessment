import Box from "@mui/material/Box";
import Card from "@mui/material/Card";
import CardContent from "@mui/material/CardContent";
import Container from "@mui/material/Container";
import Typography from "@mui/material/Typography";
import { Outlet } from "react-router-dom";

/**
 * Centered layout for authentication flows (login, etc.).
 * Wired to routes when auth pages are implemented.
 */
export function AuthLayout() {
  return (
    <Box
      sx={{
        minHeight: "100vh",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        bgcolor: "background.default",
        px: 2,
      }}
    >
      <Container maxWidth="sm">
        <Card elevation={2}>
          <CardContent sx={{ p: { xs: 3, sm: 4 } }}>
            <Typography
              variant="h5"
              component="h1"
              gutterBottom
              sx={{ textAlign: "center" }}
            >
              Support Tickets
            </Typography>
            <Outlet />
          </CardContent>
        </Card>
      </Container>
    </Box>
  );
}
