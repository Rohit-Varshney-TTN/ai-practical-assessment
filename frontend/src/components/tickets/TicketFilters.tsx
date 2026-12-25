import FileDownloadOutlinedIcon from "@mui/icons-material/FileDownloadOutlined";
import RestartAltOutlinedIcon from "@mui/icons-material/RestartAltOutlined";
import SearchOutlinedIcon from "@mui/icons-material/SearchOutlined";
import Alert from "@mui/material/Alert";
import Box from "@mui/material/Box";
import Button from "@mui/material/Button";
import Divider from "@mui/material/Divider";
import ToggleButton from "@mui/material/ToggleButton";
import ToggleButtonGroup from "@mui/material/ToggleButtonGroup";
import FormControl from "@mui/material/FormControl";
import InputLabel from "@mui/material/InputLabel";
import MenuItem from "@mui/material/MenuItem";
import Select from "@mui/material/Select";
import Stack from "@mui/material/Stack";
import TextField from "@mui/material/TextField";
import Typography from "@mui/material/Typography";
import { useEffect, useState } from "react";

import {
  TICKET_FILTER_PRIORITIES,
  TICKET_LIST_SCOPES,
  TICKET_SEARCH_DEBOUNCE_MS,
  TICKET_STATUSES,
} from "@/constants/tickets";
import { useDebouncedValue } from "@/hooks/useDebouncedValue";
import type { TicketListParams, TicketListScope } from "@/types/ticket";
import type { UserSummary } from "@/types/user";
import { formatUserName } from "@/utils/format";

type TicketFiltersProps = {
  scope: TicketListScope;
  onScopeChange: (scope: TicketListScope) => void;
  filters: Pick<
    TicketListParams,
    "title" | "description" | "status" | "priority" | "assignedUser"
  >;
  hasActiveFilters: boolean;
  users: UserSummary[];
  usersLoading: boolean;
  exporting: boolean;
  onFiltersChange: (
    updates: Partial<
      Pick<
        TicketListParams,
        "title" | "description" | "status" | "priority" | "assignedUser"
      >
    >,
  ) => void;
  onClearFilters: () => void;
  onExport: () => void;
};

const fieldSx = {
  minWidth: { xs: "100%", sm: 160, lg: 0 },
  flex: { lg: "1 1 0" },
  "& .MuiOutlinedInput-root": { bgcolor: "background.paper" },
  "& .MuiInputBase-input": { fontSize: "0.8125rem" },
  "& .MuiInputLabel-root": { fontSize: "0.8125rem" },
} as const;

const inlineLabelSx = {
  fontWeight: 800,
  fontSize: "0.75rem",
  letterSpacing: 0.45,
  textTransform: "uppercase",
  color: "text.secondary",
  whiteSpace: "nowrap",
} as const;

export function TicketFilters({
  scope,
  onScopeChange,
  filters,
  hasActiveFilters,
  users,
  usersLoading,
  exporting,
  onFiltersChange,
  onClearFilters,
  onExport,
}: TicketFiltersProps) {
  const [titleInput, setTitleInput] = useState(filters.title ?? "");
  const [descriptionInput, setDescriptionInput] = useState(filters.description ?? "");
  const debouncedTitle = useDebouncedValue(titleInput, TICKET_SEARCH_DEBOUNCE_MS);
  const debouncedDescription = useDebouncedValue(
    descriptionInput,
    TICKET_SEARCH_DEBOUNCE_MS,
  );

  useEffect(() => {
    setTitleInput(filters.title ?? "");
  }, [filters.title]);

  useEffect(() => {
    setDescriptionInput(filters.description ?? "");
  }, [filters.description]);

  useEffect(() => {
    if (debouncedTitle !== (filters.title ?? "")) {
      onFiltersChange({ title: debouncedTitle || undefined });
    }
  }, [debouncedTitle, filters.title, onFiltersChange]);

  useEffect(() => {
    if (debouncedDescription !== (filters.description ?? "")) {
      onFiltersChange({ description: debouncedDescription || undefined });
    }
  }, [debouncedDescription, filters.description, onFiltersChange]);

  return (
    <Stack spacing={1.25}>
      <Stack
        direction={{ xs: "column", sm: "row" }}
        spacing={1}
        sx={{ alignItems: { xs: "flex-start", sm: "center" }, flexWrap: "wrap", gap: 1 }}
      >
        <Typography variant="caption" sx={inlineLabelSx}>
          View
        </Typography>
        <ToggleButtonGroup
          exclusive
          size="small"
          value={scope}
          onChange={(_, value: TicketListScope | null) => {
            if (value) {
              onScopeChange(value);
            }
          }}
          aria-label="Ticket list scope"
          sx={(theme) => ({
            p: 0.35,
            gap: 0.35,
            borderRadius: 2,
            bgcolor:
              theme.palette.mode === "light"
                ? "rgba(0,0,0,0.06)"
                : "rgba(255,255,255,0.06)",
            "& .MuiToggleButtonGroup-grouped": {
              border: 0,
              margin: 0,
              borderRadius: "8px !important",
            },
            "& .MuiToggleButton-root": {
              px: 1.25,
              py: 0.5,
              fontSize: "0.8125rem",
              textTransform: "none",
              fontWeight: 600,
              "&.Mui-selected": {
                bgcolor: "background.paper",
                color: "primary.main",
              },
            },
          })}
        >
          {TICKET_LIST_SCOPES.map((item) => (
            <ToggleButton key={item.value} value={item.value}>
              {item.label}
            </ToggleButton>
          ))}
        </ToggleButtonGroup>
        <Typography variant="caption" color="text.secondary" sx={{ maxWidth: 420 }}>
          {scope === "all"
            ? "Every ticket in the workspace. Teammates can collaborate on any record."
            : "Only tickets you created. Export CSV always uses this scope."}
        </Typography>
      </Stack>

      {scope === "all" ? (
        <Alert severity="info" variant="outlined" sx={{ py: 0, "& .MuiAlert-message": { fontSize: "0.8125rem" } }}>
          Export CSV always downloads <strong>your</strong> tickets (with the current search and
          filters applied), not the full list shown here.
        </Alert>
      ) : null}

      <Divider />

      <Stack
        direction={{ xs: "column", lg: "row" }}
        spacing={1}
        sx={{
          alignItems: { xs: "stretch", lg: "center" },
          flexWrap: "wrap",
          gap: 1,
        }}
      >
        <Stack direction="row" spacing={0.75} alignItems="center" sx={{ flexShrink: 0 }}>
          <SearchOutlinedIcon sx={{ fontSize: 18, color: "text.secondary" }} />
          <Typography variant="caption" sx={inlineLabelSx}>
            Search
          </Typography>
        </Stack>

        <TextField
          label="Title"
          placeholder="Search by title..."
          value={titleInput}
          onChange={(event) => setTitleInput(event.target.value)}
          size="small"
          sx={{ ...fieldSx, flex: { lg: "1.4 1 200px" } }}
        />

        <TextField
          label="Description"
          placeholder="Search by description..."
          value={descriptionInput}
          onChange={(event) => setDescriptionInput(event.target.value)}
          size="small"
          sx={{ ...fieldSx, flex: { lg: "1.6 1 220px" } }}
        />
      </Stack>

      <Divider />

      <Box
        sx={{
          display: "flex",
          alignItems: { xs: "stretch", md: "center" },
          flexDirection: { xs: "column", md: "row" },
          gap: 1,
          flexWrap: "wrap",
        }}
      >
        <Typography variant="caption" sx={{ ...inlineLabelSx, alignSelf: { md: "center" } }}>
          Refine
        </Typography>

        <FormControl size="small" sx={{ ...fieldSx, flex: { lg: "1 1 140px" } }} disabled={false}>
          <InputLabel id="ticket-status-filter-label">Status</InputLabel>
          <Select
            labelId="ticket-status-filter-label"
            label="Status"
            value={filters.status ?? ""}
            onChange={(event) =>
              onFiltersChange({
                status: event.target.value
                  ? (event.target.value as TicketListParams["status"])
                  : undefined,
              })
            }
          >
            <MenuItem value="">All statuses</MenuItem>
            {TICKET_STATUSES.map((status) => (
              <MenuItem key={status.value} value={status.value}>
                {status.label}
              </MenuItem>
            ))}
          </Select>
        </FormControl>

        <FormControl size="small" sx={{ ...fieldSx, flex: { lg: "1 1 140px" } }}>
          <InputLabel id="ticket-priority-filter-label">Priority</InputLabel>
          <Select
            labelId="ticket-priority-filter-label"
            label="Priority"
            value={filters.priority ?? ""}
            onChange={(event) =>
              onFiltersChange({
                priority: event.target.value
                  ? (event.target.value as TicketListParams["priority"])
                  : undefined,
              })
            }
          >
            <MenuItem value="">All priorities</MenuItem>
            {TICKET_FILTER_PRIORITIES.map((priority) => (
              <MenuItem key={priority.value} value={priority.value}>
                {priority.label}
              </MenuItem>
            ))}
          </Select>
        </FormControl>

        <FormControl size="small" sx={{ ...fieldSx, flex: { lg: "1 1 160px" } }} disabled={usersLoading}>
          <InputLabel id="ticket-assignee-filter-label">Assignee</InputLabel>
          <Select
            labelId="ticket-assignee-filter-label"
            label="Assignee"
            value={filters.assignedUser ?? ""}
            onChange={(event) =>
              onFiltersChange({
                assignedUser: event.target.value || undefined,
              })
            }
          >
            <MenuItem value="">All assignees</MenuItem>
            {users.map((user) => (
              <MenuItem key={user.id} value={user.id}>
                {formatUserName(user)}
              </MenuItem>
            ))}
          </Select>
        </FormControl>

        <Stack
          direction="row"
          spacing={1}
          sx={{ ml: { md: "auto" }, flexShrink: 0, alignSelf: { xs: "stretch", md: "center" } }}
        >
          <Button
            variant="outlined"
            size="small"
            startIcon={<RestartAltOutlinedIcon />}
            onClick={onClearFilters}
            disabled={!hasActiveFilters}
            sx={{ fontSize: "0.8125rem", whiteSpace: "nowrap" }}
          >
            Clear
          </Button>
          <Button
            variant="contained"
            size="small"
            startIcon={<FileDownloadOutlinedIcon />}
            onClick={onExport}
            disabled={exporting}
            sx={{ fontSize: "0.8125rem", whiteSpace: "nowrap" }}
          >
            {exporting ? "Exporting…" : "Export CSV"}
          </Button>
        </Stack>
      </Box>
    </Stack>
  );
}