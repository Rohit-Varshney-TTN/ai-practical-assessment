import Alert from "@mui/material/Alert";
import Box from "@mui/material/Box";
import Button from "@mui/material/Button";
import Grid from "@mui/material/Grid";
import MenuItem from "@mui/material/MenuItem";
import Stack from "@mui/material/Stack";
import { useEffect, useState } from "react";
import { useForm } from "react-hook-form";

import { ThemedContentPanel } from "@/components/common/ThemedContentPanel";
import { ControlledSelectField } from "@/components/forms/ControlledSelectField";
import { ControlledTextField } from "@/components/forms/ControlledTextField";
import { ConfirmDialog } from "@/components/ui/ConfirmDialog";
import { DESCRIPTION_MAX_LENGTH, TICKET_PRIORITIES, TITLE_MAX_LENGTH } from "@/constants/validation";
import type { TicketFormValues } from "@/types/ticketForm";
import { defaultTicketFormValues } from "@/types/ticketForm";
import type { UserSummary } from "@/types/user";
import { applyServerErrorsToForm } from "@/utils/applyServerErrors";
import type { ApiError } from "@/utils/apiError";
import { validateDescription, validateTitle } from "@/utils/formValidation";
import { formatUserName } from "@/utils/format";

const fieldSurfaceSx = {
  "& .MuiOutlinedInput-root": { bgcolor: "background.paper" },
};

type TicketFormProps = {
  mode: "create" | "edit";
  defaultValues?: TicketFormValues;
  users: UserSummary[];
  usersLoading?: boolean;
  usersErrorMessage?: string;
  submitting?: boolean;
  serverError?: ApiError | null;
  embedded?: boolean;
  onSubmit: (values: TicketFormValues) => void | Promise<void>;
  onCancel: () => void;
};

export function TicketForm({
  mode,
  defaultValues = defaultTicketFormValues,
  users,
  usersLoading = false,
  usersErrorMessage,
  submitting = false,
  serverError = null,
  embedded = false,
  onSubmit,
  onCancel,
}: TicketFormProps) {
  const [confirmCancelOpen, setConfirmCancelOpen] = useState(false);

  const {
    control,
    register,
    handleSubmit,
    reset,
    setError,
    formState: { errors, isDirty },
  } = useForm<TicketFormValues>({
    defaultValues,
  });

  useEffect(() => {
    reset(defaultValues);
  }, [defaultValues, reset]);

  useEffect(() => {
    if (serverError) {
      applyServerErrorsToForm(setError, serverError);
    }
  }, [serverError, setError]);

  const submitLabel = mode === "create" ? "Create ticket" : "Save changes";
  const panelTitle = mode === "create" ? "Ticket details" : "Update fields";

  const handleFormSubmit = handleSubmit((values) => {
    void onSubmit(values);
  });

  const handleCancelClick = () => {
    if (isDirty) {
      setConfirmCancelOpen(true);
      return;
    }

    onCancel();
  };

  const form = (
    <Stack
      component="form"
      spacing={2.5}
      onSubmit={(event) => {
        void handleFormSubmit(event);
      }}
      noValidate
    >
      {errors.root ? <Alert severity="error">{errors.root.message}</Alert> : null}

      {usersErrorMessage ? (
        <Alert severity="warning">
          {usersErrorMessage} You can still save the ticket without changing the assignee.
        </Alert>
      ) : null}

      <ControlledTextField<TicketFormValues>
        name="title"
        register={register}
        label="Title"
        required
        fullWidth
        size="small"
        sx={fieldSurfaceSx}
        slotProps={{ htmlInput: { maxLength: TITLE_MAX_LENGTH } }}
        rules={{ validate: validateTitle }}
        errorMessage={errors.title?.message}
        disabled={submitting}
      />

      <ControlledTextField<TicketFormValues>
        name="description"
        register={register}
        label="Description"
        required
        fullWidth
        size="small"
        multiline
        minRows={4}
        sx={fieldSurfaceSx}
        slotProps={{ htmlInput: { maxLength: DESCRIPTION_MAX_LENGTH } }}
        rules={{ validate: validateDescription }}
        errorMessage={errors.description?.message}
        disabled={submitting}
      />

      <Grid container spacing={2}>
        <Grid size={{ xs: 12, sm: 6 }}>
          <Box sx={fieldSurfaceSx}>
          <ControlledSelectField<TicketFormValues>
            name="priority"
            control={control}
            label="Priority"
            size="small"
            disabled={submitting}
          >
            {TICKET_PRIORITIES.map((priority) => (
              <MenuItem key={priority.value} value={priority.value}>
                {priority.label}
              </MenuItem>
            ))}
          </ControlledSelectField>
          </Box>
        </Grid>
        <Grid size={{ xs: 12, sm: 6 }}>
          <Box sx={fieldSurfaceSx}>
          <ControlledSelectField<TicketFormValues>
            name="assignedUserId"
            control={control}
            label="Assignee"
            size="small"
            disabled={submitting || usersLoading}
          >
            <MenuItem value="">Unassigned</MenuItem>
            {users.map((user) => (
              <MenuItem key={user.id} value={user.id}>
                {formatUserName(user)}
              </MenuItem>
            ))}
          </ControlledSelectField>
          </Box>
        </Grid>
      </Grid>

      <Stack
        direction={{ xs: "column-reverse", sm: "row" }}
        spacing={1.5}
        sx={{ justifyContent: "flex-end", pt: 0.5 }}
      >
        <Button type="button" variant="outlined" onClick={handleCancelClick} disabled={submitting}>
          Cancel
        </Button>
        <Button type="submit" variant="contained" disabled={submitting}>
          {submitting ? "Saving…" : submitLabel}
        </Button>
      </Stack>
    </Stack>
  );

  return (
    <>
      {embedded ? (
        form
      ) : (
        <ThemedContentPanel
          title={panelTitle}
          subtitle={mode === "create" ? "Required fields are marked with *" : undefined}
        >
          {form}
        </ThemedContentPanel>
      )}

      <ConfirmDialog
        open={confirmCancelOpen}
        title="Discard changes?"
        description="You have unsaved changes. Leave without saving?"
        confirmLabel="Leave"
        cancelLabel="Stay"
        onConfirm={() => {
          setConfirmCancelOpen(false);
          onCancel();
        }}
        onCancel={() => setConfirmCancelOpen(false)}
      />
    </>
  );
}