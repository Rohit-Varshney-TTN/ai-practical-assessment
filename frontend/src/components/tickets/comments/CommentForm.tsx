import Alert from "@mui/material/Alert";
import Button from "@mui/material/Button";
import Stack from "@mui/material/Stack";
import { useEffect } from "react";
import { useForm } from "react-hook-form";

import { ControlledTextField } from "@/components/forms/ControlledTextField";
import { COMMENT_MAX_LENGTH } from "@/constants/validation";
import { applyServerErrorsToForm } from "@/utils/applyServerErrors";
import type { ApiError } from "@/utils/apiError";
import { validateCommentMessage } from "@/utils/formValidation";

export type CommentFormValues = {
  message: string;
};

const defaultValues: CommentFormValues = {
  message: "",
};

type CommentFormProps = {
  submitting?: boolean;
  serverError?: ApiError | null;
  onSubmit: (values: CommentFormValues) => void | Promise<void>;
};

export function CommentForm({
  submitting = false,
  serverError = null,
  onSubmit,
}: CommentFormProps) {
  const {
    register,
    handleSubmit,
    reset,
    setError,
    formState: { errors },
  } = useForm<CommentFormValues>({
    defaultValues,
  });

  useEffect(() => {
    if (serverError) {
      applyServerErrorsToForm(setError, serverError);
    }
  }, [serverError, setError]);

  const handleFormSubmit = handleSubmit(async (values) => {
    try {
      await onSubmit(values);
      reset(defaultValues);
    } catch {
      // Server errors are surfaced via the serverError prop.
    }
  });

  return (
    <Stack
      component="form"
      spacing={2}
      onSubmit={(event) => {
        void handleFormSubmit(event);
      }}
      noValidate
    >
      {errors.root ? <Alert severity="error">{errors.root.message}</Alert> : null}

      <ControlledTextField<CommentFormValues>
        name="message"
        register={register}
        label="Add a comment"
        required
        fullWidth
        multiline
        minRows={3}
        placeholder="Share an update or ask a question..."
        slotProps={{ htmlInput: { maxLength: COMMENT_MAX_LENGTH } }}
        rules={{ validate: validateCommentMessage }}
        errorMessage={errors.message?.message}
        disabled={submitting}
      />

      <Stack direction="row" sx={{ justifyContent: "flex-end" }}>
        <Button type="submit" variant="contained" disabled={submitting}>
          {submitting ? "Posting..." : "Post comment"}
        </Button>
      </Stack>
    </Stack>
  );
}
