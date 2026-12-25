import axios from "axios";

import type { ApiErrorBody } from "@/types/api";

export class ApiError extends Error {
  readonly code: string;
  readonly status: number;
  readonly details: ApiErrorBody["error"]["details"];

  constructor(
    message: string,
    {
      code,
      status,
      details = [],
    }: {
      code: string;
      status: number;
      details?: ApiErrorBody["error"]["details"];
    },
  ) {
    super(message);
    this.name = "ApiError";
    this.code = code;
    this.status = status;
    this.details = details;
  }
}

export function parseApiError(error: unknown): ApiError {
  if (error instanceof ApiError) {
    return error;
  }

  if (axios.isAxiosError(error)) {
    const status = error.response?.status ?? 0;
    const body = error.response?.data as ApiErrorBody & {
      detail?: string | Array<{ string?: string; message?: string }>;
      code?: string;
    };

    if (body?.error) {
      return new ApiError(body.error.message, {
        code: body.error.code,
        status,
        details: body.error.details,
      });
    }

    if (status === 401) {
      return new ApiError("Your session expired. Please sign in again.", {
        code: body?.code ?? "AUTHENTICATION_REQUIRED",
        status,
      });
    }

    if (typeof body?.detail === "string" && body.detail.trim()) {
      return new ApiError(body.detail, {
        code: body.code ?? "VALIDATION_ERROR",
        status,
      });
    }

    return new ApiError(error.message || "Request failed.", {
      code: "NETWORK_ERROR",
      status,
    });
  }

  if (error instanceof Error) {
    return new ApiError(error.message, { code: "UNKNOWN_ERROR", status: 0 });
  }

  return new ApiError("An unexpected error occurred.", {
    code: "UNKNOWN_ERROR",
    status: 0,
  });
}

export function toApiError(error: unknown, fallbackMessage: string): ApiError {
  if (error instanceof ApiError) {
    return error;
  }

  return parseApiError(error instanceof Error ? error : new Error(fallbackMessage));
}
