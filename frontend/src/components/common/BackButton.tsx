import ArrowBackOutlinedIcon from "@mui/icons-material/ArrowBackOutlined";
import Button from "@mui/material/Button";
import { Link as RouterLink } from "react-router-dom";

type BackButtonProps = {
  to: string;
  label: string;
};

export function BackButton({ to, label }: BackButtonProps) {
  return (
    <Button
      component={RouterLink}
      to={to}
      startIcon={<ArrowBackOutlinedIcon />}
      sx={{ alignSelf: "flex-start" }}
    >
      {label}
    </Button>
  );
}
