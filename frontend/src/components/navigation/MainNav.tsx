import ConfirmationNumberOutlinedIcon from "@mui/icons-material/ConfirmationNumberOutlined";
import HomeOutlinedIcon from "@mui/icons-material/HomeOutlined";
import Button from "@mui/material/Button";
import Stack from "@mui/material/Stack";
import type { ReactNode } from "react";
import { Link as RouterLink, useLocation } from "react-router-dom";

import { paths } from "@/routes/paths";

type NavItem = {
  label: string;
  to: string;
  icon?: ReactNode;
};

const navItems: NavItem[] = [
  {
    label: "Home",
    to: paths.home,
    icon: <HomeOutlinedIcon fontSize="small" />,
  },
  {
    label: "Tickets",
    to: paths.tickets,
    icon: <ConfirmationNumberOutlinedIcon fontSize="small" />,
  },
];

export function MainNav() {
  const location = useLocation();

  return (
    <Stack component="nav" direction="row" spacing={1} aria-label="Main navigation">
      {navItems.map((item) => {
        const isActive =
          item.to === paths.home
            ? location.pathname === paths.home
            : location.pathname.startsWith(item.to);

        return (
          <Button
            key={item.to}
            component={RouterLink}
            to={item.to}
            color="inherit"
            size="small"
            startIcon={item.icon}
            variant={isActive ? "outlined" : "text"}
            sx={{
              borderColor: isActive ? "rgba(255,255,255,0.5)" : "transparent",
            }}
          >
            {item.label}
          </Button>
        );
      })}
    </Stack>
  );
}
