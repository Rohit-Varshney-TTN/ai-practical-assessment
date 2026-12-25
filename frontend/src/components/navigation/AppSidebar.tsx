import Box from "@mui/material/Box";
import Drawer from "@mui/material/Drawer";
import List from "@mui/material/List";
import ListItemButton from "@mui/material/ListItemButton";
import ListItemIcon from "@mui/material/ListItemIcon";
import ListItemText from "@mui/material/ListItemText";
import Stack from "@mui/material/Stack";
import { alpha, useTheme, type Theme } from "@mui/material/styles";
import { Link as RouterLink, useLocation } from "react-router-dom";

import { isNavItemActive, mainNavItems } from "@/components/navigation/navItems";
import { APP_TOP_BAR_HEIGHT } from "@/components/navigation/AppTopBar";

export const SIDEBAR_WIDTH = 260;

type SidebarTokens = {
  background: string;
  color: string;
  borderRight: string;
  hoverBg: string;
  activeBorder: string;
};

function getSidebarTokens(theme: Theme): SidebarTokens {
  if (theme.palette.mode === "light") {
    return {
      background: theme.palette.primary.main,
      color: theme.palette.primary.contrastText,
      borderRight: "0",
      hoverBg: "rgba(255, 255, 255, 0.12)",
      activeBorder: "rgba(255, 255, 255, 0.55)",
    };
  }

  return {
    background: "#0c1729",
    color: "#e8edf7",
    borderRight: `1px solid ${alpha("#94a3b8", 0.12)}`,
    hoverBg: alpha(theme.palette.primary.light, 0.16),
    activeBorder: alpha(theme.palette.primary.light, 0.55),
  };
}

function sidebarSurfaceSx(theme: Theme) {
  const tokens = getSidebarTokens(theme);
  return {
    width: SIDEBAR_WIDTH,
    boxSizing: "border-box",
    bgcolor: tokens.background,
    color: tokens.color,
    borderRight: tokens.borderRight,
  } as const;
}

function navButtonSx(theme: Theme) {
  const tokens = getSidebarTokens(theme);
  return {
    color: "inherit",
    borderRadius: 1.5,
    mb: 0.5,
    border: "1px solid transparent",
    "& .MuiListItemIcon-root": {
      color: "inherit",
      minWidth: 40,
    },
    "&:hover": {
      bgcolor: tokens.hoverBg,
    },
    "&.Mui-selected": {
      bgcolor: tokens.hoverBg,
      borderColor: tokens.activeBorder,
      "&:hover": {
        bgcolor: tokens.hoverBg,
      },
    },
  };
}

type AppSidebarProps = {
  mobile?: {
    open: boolean;
    onClose: () => void;
  };
};

function SidebarContent({ onNavigate }: { onNavigate?: () => void }) {
  const theme = useTheme();
  const location = useLocation();

  return (
    <Stack sx={{ height: "100%", color: "inherit", overflow: "hidden" }}>
      <List component="nav" aria-label="Main navigation" sx={{ px: 1, py: 2, flexGrow: 1, overflow: "hidden" }}>
        {mainNavItems.map((item) => {
          const active = isNavItemActive(location.pathname, item);
          return (
            <ListItemButton
              key={item.to}
              component={RouterLink}
              to={item.to}
              selected={active}
              onClick={onNavigate}
              sx={navButtonSx(theme)}
            >
              <ListItemIcon>{item.icon}</ListItemIcon>
              <ListItemText
                primary={item.label}
                primaryTypographyProps={{ fontWeight: active ? 700 : 500 }}
              />
            </ListItemButton>
          );
        })}
      </List>
    </Stack>
  );
}

export function AppSidebar(props: AppSidebarProps) {
  const { mobile } = props;
  const theme = useTheme();

  return (
    <>
      <Drawer
        variant="temporary"
        open={mobile?.open ?? false}
        onClose={mobile?.onClose ?? (() => undefined)}
        ModalProps={{ keepMounted: true }}
        sx={{
          display: { xs: "block", sm: "none" },
          "& .MuiDrawer-paper": {
            ...sidebarSurfaceSx(theme),
            top: APP_TOP_BAR_HEIGHT,
            height: `calc(100% - ${APP_TOP_BAR_HEIGHT}px)`,
          },
        }}
      >
        <SidebarContent onNavigate={mobile?.onClose} />
      </Drawer>

      <Box
        component="aside"
        aria-label="Sidebar navigation"
        sx={{
          display: { xs: "none", sm: "flex" },
          flexDirection: "column",
          flexShrink: 0,
          alignSelf: "stretch",
          position: "sticky",
          top: APP_TOP_BAR_HEIGHT,
          height: `calc(100vh - ${APP_TOP_BAR_HEIGHT}px)`,
          overflow: "hidden",
          ...sidebarSurfaceSx(theme),
        }}
      >
        <SidebarContent />
      </Box>
    </>
  );
}