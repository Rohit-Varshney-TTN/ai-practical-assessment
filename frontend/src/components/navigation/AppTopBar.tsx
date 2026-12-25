import AccountCircleOutlinedIcon from "@mui/icons-material/AccountCircleOutlined";
import DarkModeOutlinedIcon from "@mui/icons-material/DarkModeOutlined";
import LightModeOutlinedIcon from "@mui/icons-material/LightModeOutlined";
import LogoutOutlinedIcon from "@mui/icons-material/LogoutOutlined";
import MenuIcon from "@mui/icons-material/Menu";
import AppBar from "@mui/material/AppBar";
import Avatar from "@mui/material/Avatar";
import Box from "@mui/material/Box";
import Divider from "@mui/material/Divider";
import IconButton from "@mui/material/IconButton";
import ListItemIcon from "@mui/material/ListItemIcon";
import ListItemText from "@mui/material/ListItemText";
import Menu from "@mui/material/Menu";
import MenuItem from "@mui/material/MenuItem";
import Toolbar from "@mui/material/Toolbar";
import Typography from "@mui/material/Typography";
import type { Theme } from "@mui/material/styles";
import { useState, type MouseEvent } from "react";

import { appEnv } from "@/utils/env";

/** Toolbar height used to offset the mobile drawer below the navbar. */
export const APP_TOP_BAR_HEIGHT = 56;

type AppTopBarProps = {
  userName?: string;
  userEmail?: string;
  themeMode: "light" | "dark";
  onToggleTheme: () => void;
  onLogout: () => void;
  onOpenMobileNav?: () => void;
};

function userInitials(userName?: string): string {
  if (!userName) {
    return "?";
  }
  const parts = userName.trim().split(/\s+/);
  if (parts.length >= 2) {
    return `${parts[0]?.[0] ?? ""}${parts[1]?.[0] ?? ""}`.toUpperCase();
  }
  return (parts[0]?.slice(0, 2) ?? "?").toUpperCase();
}

export function AppTopBar({
  userName,
  userEmail,
  themeMode,
  onToggleTheme,
  onLogout,
  onOpenMobileNav,
}: AppTopBarProps) {
  const [anchorEl, setAnchorEl] = useState<null | HTMLElement>(null);
  const menuOpen = Boolean(anchorEl);

  const handleProfileOpen = (event: MouseEvent<HTMLElement>) => {
    setAnchorEl(event.currentTarget);
  };

  const handleProfileClose = () => {
    setAnchorEl(null);
  };

  const handleLogoutClick = () => {
    handleProfileClose();
    onLogout();
  };

  const handleThemeClick = () => {
    handleProfileClose();
    onToggleTheme();
  };

  return (
    <AppBar
      position="sticky"
      color="default"
      elevation={0}
      sx={{
        width: "100%",
        zIndex: (theme: Theme) => theme.zIndex.drawer + 1,
      }}
    >
      <Toolbar sx={{ gap: 1, minHeight: { xs: APP_TOP_BAR_HEIGHT, sm: 64 } }}>
        {onOpenMobileNav ? (
          <IconButton
            edge="start"
            color="inherit"
            aria-label="Open navigation menu"
            onClick={onOpenMobileNav}
            sx={{ display: { xs: "inline-flex", sm: "none" }, mr: 0.5 }}
          >
            <MenuIcon />
          </IconButton>
        ) : null}

        <Typography
          variant="h6"
          component="div"
          sx={{ fontWeight: 700, flexGrow: 1, minWidth: 0 }}
          noWrap
        >
          {appEnv.appName}
        </Typography>

        <IconButton
          onClick={handleProfileOpen}
          aria-label="Open profile menu"
          aria-controls={menuOpen ? "profile-menu" : undefined}
          aria-haspopup="true"
          aria-expanded={menuOpen ? "true" : undefined}
          color="inherit"
          size="large"
        >
          {userName ? (
            <Avatar
              sx={{
                width: 36,
                height: 36,
                bgcolor: "primary.main",
                color: "primary.contrastText",
                fontSize: "0.9rem",
                fontWeight: 700,
              }}
            >
              {userInitials(userName)}
            </Avatar>
          ) : (
            <AccountCircleOutlinedIcon sx={{ fontSize: 36 }} color="action" />
          )}
        </IconButton>

        <Menu
          id="profile-menu"
          anchorEl={anchorEl}
          open={menuOpen}
          onClose={handleProfileClose}
          onClick={handleProfileClose}
          transformOrigin={{ horizontal: "right", vertical: "top" }}
          anchorOrigin={{ horizontal: "right", vertical: "bottom" }}
          slotProps={{
            paper: {
              elevation: 2,
              sx: { minWidth: 220, mt: 0.5 },
            },
          }}
        >
          {userName ? (
            <Box sx={{ px: 2, py: 1.25, maxWidth: 280 }}>
              <Typography variant="subtitle2" noWrap>
                {userName}
              </Typography>
              {userEmail ? (
                <Typography
                  variant="caption"
                  color="text.secondary"
                  noWrap
                  sx={{ display: "block" }}
                >
                  {userEmail}
                </Typography>
              ) : null}
            </Box>
          ) : null}
          {userName ? <Divider /> : null}
          <MenuItem onClick={handleThemeClick}>
            <ListItemIcon>
              {themeMode === "light" ? (
                <DarkModeOutlinedIcon fontSize="small" />
              ) : (
                <LightModeOutlinedIcon fontSize="small" />
              )}
            </ListItemIcon>
            <ListItemText>
              {themeMode === "light" ? "Dark mode" : "Light mode"}
            </ListItemText>
          </MenuItem>
          <MenuItem onClick={handleLogoutClick}>
            <ListItemIcon>
              <LogoutOutlinedIcon fontSize="small" />
            </ListItemIcon>
            <ListItemText>Sign out</ListItemText>
          </MenuItem>
        </Menu>
      </Toolbar>
    </AppBar>
  );
}