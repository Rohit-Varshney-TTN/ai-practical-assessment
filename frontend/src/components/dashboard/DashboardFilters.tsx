import RestartAltOutlinedIcon from "@mui/icons-material/RestartAltOutlined";
import Box from "@mui/material/Box";
import Chip from "@mui/material/Chip";
import Divider from "@mui/material/Divider";
import IconButton from "@mui/material/IconButton";
import Stack from "@mui/material/Stack";
import TextField from "@mui/material/TextField";
import ToggleButton from "@mui/material/ToggleButton";
import ToggleButtonGroup from "@mui/material/ToggleButtonGroup";
import Tooltip from "@mui/material/Tooltip";
import Typography from "@mui/material/Typography";
import { alpha } from "@mui/material/styles";

import { DATE_RANGE_PRESETS } from "@/constants/dashboard";
import { TICKET_FILTER_PRIORITIES, TICKET_STATUSES } from "@/constants/tickets";
import type { DateRangePreset } from "@/types/analytics";
import type { TicketPriority, TicketStatus } from "@/types/ticket";

type DashboardFiltersProps = {
  preset: DateRangePreset;
  startDate: string;
  endDate: string;
  statuses: TicketStatus[];
  priorities: TicketPriority[];
  onPresetChange: (preset: DateRangePreset) => void;
  onCustomRangeChange: (field: "start" | "end", value: string) => void;
  onToggleStatus: (status: TicketStatus) => void;
  onTogglePriority: (priority: TicketPriority) => void;
  onClearFilters: () => void;
};

const inlineLabelSx = {
  fontWeight: 800,
  fontSize: "0.75rem",
  letterSpacing: 0.45,
  textTransform: "uppercase",
  color: "text.secondary",
  whiteSpace: "nowrap",
} as const;

const chipSx = {
  height: 30,
  "& .MuiChip-label": { px: 1, fontSize: "0.8125rem", lineHeight: 1.25 },
} as const;

const segmentedGroupSx = (theme: { palette: { mode: string; grey: { 200: string }; common: { white: string } } }) => ({
  flexShrink: 0,
  p: 0.4,
  gap: 0.4,
  borderRadius: 2,
  bgcolor:
    theme.palette.mode === "light"
      ? alpha(theme.palette.grey[200], 0.9)
      : alpha(theme.palette.common.white, 0.06),
  "& .MuiToggleButtonGroup-grouped": {
    border: 0,
    margin: 0,
    borderRadius: "8px !important",
  },
  "& .MuiToggleButton-root": {
    px: 1.1,
    py: 0.55,
    minWidth: 0,
    fontSize: "0.8125rem",
    lineHeight: 1.25,
    textTransform: "none",
    fontWeight: 600,
    color: "text.secondary",
    "&.Mui-selected": {
      color: "primary.main",
      bgcolor: "background.paper",
      boxShadow:
        theme.palette.mode === "light"
          ? `0 1px 3px ${alpha("#0f172a", 0.12)}`
          : `0 2px 6px ${alpha("#000", 0.35)}`,
      "&:hover": { bgcolor: "background.paper" },
    },
  },
});

function FilterDivider() {
  return (
    <Divider
      orientation="vertical"
      flexItem
      sx={{ alignSelf: "center", height: 32, mx: 0.25, display: { xs: "none", sm: "block" } }}
    />
  );
}

export function DashboardFilters({
  preset,
  startDate,
  endDate,
  statuses,
  priorities,
  onPresetChange,
  onCustomRangeChange,
  onToggleStatus,
  onTogglePriority,
  onClearFilters,
}: DashboardFiltersProps) {
  const hasFacetFilters = statuses.length > 0 || priorities.length > 0;

  return (
    <Box
      sx={{
        display: "flex",
        alignItems: "center",
        gap: { xs: 1.25, sm: 1.5 },
        flexWrap: "nowrap",
        overflowX: "auto",
        width: "100%",
        pb: 0.25,
        scrollbarWidth: "thin",
        "&::-webkit-scrollbar": { height: 5 },
      }}
    >
      <Stack direction="row" alignItems="center" spacing={0.75} sx={{ flexShrink: 0 }}>
        <Typography variant="caption" sx={inlineLabelSx}>
          Range
        </Typography>
        <ToggleButtonGroup
          exclusive
          size="small"
          value={preset}
          onChange={(_, value: DateRangePreset | null) => {
            if (value) {
              onPresetChange(value);
            }
          }}
          aria-label="Date range preset"
          sx={segmentedGroupSx}
        >
          {DATE_RANGE_PRESETS.map((item) => (
            <ToggleButton key={item.value} value={item.value}>
              {item.label}
            </ToggleButton>
          ))}
        </ToggleButtonGroup>
        {preset === "custom" ? (
          <Stack direction="row" spacing={0.5} alignItems="center" sx={{ flexShrink: 0 }}>
            <TextField
              type="date"
              size="small"
              value={startDate}
              onChange={(event) => onCustomRangeChange("start", event.target.value)}
              slotProps={{ inputLabel: { shrink: true } }}
              sx={{
                width: 136,
                "& .MuiOutlinedInput-root": { bgcolor: "background.paper" },
                "& .MuiInputBase-input": { py: 0.65, px: 1, fontSize: "0.8125rem" },
              }}
            />
            <Typography variant="body2" color="text.secondary" sx={{ fontSize: "0.8125rem" }}>
              –
            </Typography>
            <TextField
              type="date"
              size="small"
              value={endDate}
              onChange={(event) => onCustomRangeChange("end", event.target.value)}
              slotProps={{ inputLabel: { shrink: true } }}
              sx={{
                width: 136,
                "& .MuiOutlinedInput-root": { bgcolor: "background.paper" },
                "& .MuiInputBase-input": { py: 0.65, px: 1, fontSize: "0.8125rem" },
              }}
            />
          </Stack>
        ) : null}
      </Stack>

      <FilterDivider />

      <Stack direction="row" alignItems="center" spacing={0.5} sx={{ flexShrink: 0 }}>
        <Typography variant="caption" sx={inlineLabelSx}>
          Status
        </Typography>
        <Box sx={{ display: "flex", flexWrap: "nowrap", gap: 0.5 }}>
          {TICKET_STATUSES.map((item) => {
            const selected = statuses.includes(item.value);
            return (
              <Chip
                key={item.value}
                label={item.label}
                size="small"
                clickable
                color={selected ? "primary" : "default"}
                variant={selected ? "filled" : "outlined"}
                onClick={() => onToggleStatus(item.value)}
                sx={{
                  ...chipSx,
                  fontWeight: selected ? 700 : 500,
                }}
              />
            );
          })}
        </Box>
      </Stack>

      <FilterDivider />

      <Stack direction="row" alignItems="center" spacing={0.5} sx={{ flexShrink: 0 }}>
        <Typography variant="caption" sx={inlineLabelSx}>
          Priority
        </Typography>
        <Box sx={{ display: "flex", flexWrap: "nowrap", gap: 0.5 }}>
          {TICKET_FILTER_PRIORITIES.map((item) => {
            const selected = priorities.includes(item.value);
            return (
              <Chip
                key={item.value}
                label={item.label}
                size="small"
                clickable
                color={selected ? "secondary" : "default"}
                variant={selected ? "filled" : "outlined"}
                onClick={() => onTogglePriority(item.value)}
                sx={{
                  ...chipSx,
                  fontWeight: selected ? 700 : 500,
                }}
              />
            );
          })}
        </Box>
        {hasFacetFilters ? (
          <Tooltip title="Clear status & priority">
            <IconButton size="small" aria-label="Clear filters" onClick={onClearFilters} sx={{ ml: 0.25 }}>
              <RestartAltOutlinedIcon sx={{ fontSize: 20 }} />
            </IconButton>
          </Tooltip>
        ) : null}
      </Stack>
    </Box>
  );
}