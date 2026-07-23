import LogoutOutlinedIcon from "@mui/icons-material/LogoutOutlined";
import ConfirmationNumberOutlinedIcon from "@mui/icons-material/ConfirmationNumberOutlined";
import DarkModeOutlinedIcon from "@mui/icons-material/DarkModeOutlined";
import LightModeOutlinedIcon from "@mui/icons-material/LightModeOutlined";
import AppBar from "@mui/material/AppBar";
import Box from "@mui/material/Box";
import Button from "@mui/material/Button";
import Container from "@mui/material/Container";
import IconButton from "@mui/material/IconButton";
import Stack from "@mui/material/Stack";
import Toolbar from "@mui/material/Toolbar";
import Typography from "@mui/material/Typography";
import { Outlet, useNavigate } from "react-router-dom";

import { MainNav } from "@/components/navigation/MainNav";
import { useAuth } from "@/context/AuthContext";
import { useThemeMode } from "@/context/ThemeModeContext";
import { paths } from "@/routes/paths";
import { appEnv } from "@/utils/env";

function formatUserName(firstName: string, lastName: string): string {
  return `${firstName} ${lastName}`.trim();
}

/**
 * Primary application shell with header navigation, content area, and footer.
 */
export function AppLayout() {
  const navigate = useNavigate();
  const { mode, toggleMode } = useThemeMode();
  const { user, logout } = useAuth();

  const handleLogout = async () => {
    await logout();
    navigate(paths.login, { replace: true });
  };

  return (
    <Box sx={{ display: "flex", flexDirection: "column", minHeight: "100vh" }}>
      <Button
        href="#main-content"
        sx={{
          position: "absolute",
          left: -9999,
          zIndex: (theme) => theme.zIndex.tooltip + 1,
          "&:focus": {
            left: 16,
            top: 16,
          },
        }}
      >
        Skip to main content
      </Button>

      <AppBar position="static" elevation={0}>
        <Toolbar sx={{ gap: 2 }}>
          <ConfirmationNumberOutlinedIcon sx={{ mr: 0.5 }} />
          <Typography
            variant="h6"
            component="div"
            sx={{ mr: { xs: 0, md: 2 }, whiteSpace: "nowrap" }}
          >
            {appEnv.appName}
          </Typography>
          <Box sx={{ flexGrow: 1, display: { xs: "none", sm: "block" } }}>
            <MainNav />
          </Box>
          <Stack direction="row" spacing={1} sx={{ ml: "auto", alignItems: "center" }}>
            <Box sx={{ display: { xs: "block", sm: "none" } }}>
              <MainNav />
            </Box>
            {user ? (
              <Typography
                variant="body2"
                color="inherit"
                sx={{ display: { xs: "none", md: "block" }, mr: 1 }}
              >
                {formatUserName(user.first_name, user.last_name)}
              </Typography>
            ) : null}
            <Button
              color="inherit"
              size="small"
              startIcon={<LogoutOutlinedIcon />}
              onClick={() => void handleLogout()}
              aria-label="Sign out"
            >
              Sign out
            </Button>
            <IconButton
              color="inherit"
              onClick={toggleMode}
              aria-label={
                mode === "light" ? "Switch to dark mode" : "Switch to light mode"
              }
            >
              {mode === "light" ? <DarkModeOutlinedIcon /> : <LightModeOutlinedIcon />}
            </IconButton>
          </Stack>
        </Toolbar>
      </AppBar>

      <Box component="main" id="main-content" sx={{ flexGrow: 1, py: 4 }}>
        <Container maxWidth="lg">
          <Outlet />
        </Container>
      </Box>

      <Box
        component="footer"
        sx={{
          py: 2,
          px: 2,
          mt: "auto",
          borderTop: 1,
          borderColor: "divider",
          textAlign: "center",
        }}
      >
        <Typography variant="caption" color="text.secondary">
          Internal Support Ticket Management System
        </Typography>
      </Box>
    </Box>
  );
}
