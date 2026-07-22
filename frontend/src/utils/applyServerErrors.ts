import type { FieldPath, UseFormSetError } from "react-hook-form";

import type { ApiError } from "@/utils/apiError";

const API_FIELD_MAP: Record<string, string> = {
  assigned_user_id: "assignedUserId",
  non_field_errors: "root",
};

/**
 * Map API validation details onto React Hook Form field errors.
 */
export function applyServerErrorsToForm<T extends Record<string, unknown>>(
  setError: UseFormSetError<T>,
  error: ApiError,
): void {
  if (error.details.length > 0) {
    for (const detail of error.details) {
      const mappedField = API_FIELD_MAP[detail.field] ?? detail.field;

      if (mappedField === "root") {
        setError("root" as FieldPath<T>, { type: "server", message: detail.message });
      } else {
        setError(mappedField as FieldPath<T>, {
          type: "server",
          message: detail.message,
        });
      }
    }
    return;
  }

  setError("root" as FieldPath<T>, { type: "server", message: error.message });
}
