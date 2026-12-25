import Box from "@mui/material/Box";
import Button from "@mui/material/Button";
import Typography from "@mui/material/Typography";
import { useState } from "react";
import { Outlet, useNavigate } from "react-router-dom";

import { AssistantChatWidget } from "@/components/assistant";
import { AppSidebar } from "@/components/navigation/AppSidebar";
import { AppTopBar } from "@/components/navigation/AppTopBar";
import { AssistantChatProvider } from "@/context/AssistantChatContext";
import { useAuth } from "@/context/AuthContext";
import { useThemeMode } from "@/context/ThemeModeContext";
import { paths } from "@/routes/paths";

function formatUserName(firstName: string, lastName: string): string {
  return `${firstName} ${lastName}`.trim();
}

/**
 * Full-width top bar with sidebar and content below.
 */
function AppLayoutFrame() {
  const navigate = useNavigate();
  const { mode, toggleMode } = useThemeMode();
  const { user, logout } = useAuth();
  const [mobileNavOpen, setMobileNavOpen] = useState(false);

  const handleLogout = async () => {
    await logout();
    navigate(paths.login, { replace: true });
  };

  const userName = user ? formatUserName(user.first_name, user.last_name) : undefined;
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

      <AppTopBar
        userName={userName}
        userEmail={user?.email}
        themeMode={mode}
        onToggleTheme={toggleMode}
        onLogout={() => void handleLogout()}
        onOpenMobileNav={() => setMobileNavOpen(true)}
      />

      <Box sx={{ display: "flex", flex: 1, minHeight: 0 }}>
        <AppSidebar
          mobile={{
            open: mobileNavOpen,
            onClose: () => setMobileNavOpen(false),
          }}
        />

        <Box
          sx={{
            flex: 1,
            display: "flex",
            flexDirection: "column",
            minWidth: 0,
            minHeight: 0,
          }}
        >
          <Box
            component="main"
            id="main-content"
            sx={{
              flexGrow: 1,
              width: "100%",
              py: { xs: 3, sm: 4 },
              px: { xs: 2, sm: 3, md: 4 },
              overflow: "auto",
            }}
          >
            <Outlet />
          </Box>

          <Box
            component="footer"
            sx={{
              py: 2,
              px: 2,
              borderTop: 1,
              borderColor: "divider",
              textAlign: "center",
              flexShrink: 0,
            }}
          >
            <Typography variant="caption" color="text.secondary">
              Internal Support Ticket Management System
            </Typography>
          </Box>
        </Box>
      </Box>

      <AssistantChatWidget />
    </Box>
  );
}

export function AppLayout() {
  return (
    <AssistantChatProvider>
      <AppLayoutFrame />
    </AssistantChatProvider>
  );
}