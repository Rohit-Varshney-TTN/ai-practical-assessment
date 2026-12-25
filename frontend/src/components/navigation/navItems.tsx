import ConfirmationNumberOutlinedIcon from "@mui/icons-material/ConfirmationNumberOutlined";
import InsightsOutlinedIcon from "@mui/icons-material/InsightsOutlined";
import type { ReactNode } from "react";

import { paths } from "@/routes/paths";

export type NavItem = {
  label: string;
  to: string;
  icon: ReactNode;
};

export const mainNavItems: NavItem[] = [
  {
    label: "Dashboard",
    to: paths.home,
    icon: <InsightsOutlinedIcon />,
  },
  {
    label: "Tickets",
    to: paths.tickets,
    icon: <ConfirmationNumberOutlinedIcon />,
  },
];

export function isNavItemActive(pathname: string, item: NavItem): boolean {
  if (item.to === paths.home) {
    return pathname === paths.home;
  }
  return pathname.startsWith(item.to);
}