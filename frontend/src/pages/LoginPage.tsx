import Alert from "@mui/material/Alert";
import Button from "@mui/material/Button";
import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { Navigate, useLocation, useNavigate } from "react-router-dom";

import { ControlledTextField } from "@/components/forms/ControlledTextField";
import { LoadingFallback } from "@/components/ui/LoadingFallback";
import { useAuth } from "@/context/AuthContext";
import { useDocumentTitle } from "@/hooks/useDocumentTitle";
import { paths } from "@/routes/paths";
import type { LoginCredentials } from "@/types/auth";
import { applyServerErrorsToForm } from "@/utils/applyServerErrors";
import { toApiError } from "@/utils/apiError";

type LoginFormValues = LoginCredentials & {
  root?: string;
};

type LoginLocationState = {
  from?: {
    pathname: string;
    search?: string;
    hash?: string;
  };
};

export function LoginPage() {
  useDocumentTitle("Sign in");
  const navigate = useNavigate();
  const location = useLocation();
  const { isAuthenticated, isBootstrapping, login } = useAuth();
  const [submitting, setSubmitting] = useState(false);

  const {
    register,
    handleSubmit,
    setError,
    formState: { errors },
  } = useForm<LoginFormValues>({
    defaultValues: {
      email: "",
      password: "",
    },
  });

  if (isBootstrapping) {
    return <LoadingFallback />;
  }

  if (isAuthenticated) {
    const redirectTo =
      (location.state as LoginLocationState | null)?.from?.pathname ?? paths.tickets;
    return <Navigate to={redirectTo} replace />;
  }

  const onSubmit = async (values: LoginFormValues) => {
    setSubmitting(true);

    try {
      await login({
        email: values.email.trim(),
        password: values.password,
      });

      const redirectTo =
        (location.state as LoginLocationState | null)?.from?.pathname ?? paths.tickets;
      navigate(redirectTo, { replace: true });
    } catch (error) {
      applyServerErrorsToForm(setError, toApiError(error, "Unable to sign in."));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <Stack component="form" spacing={3} onSubmit={handleSubmit(onSubmit)} noValidate>
      <Typography variant="body1" color="text.secondary" sx={{ textAlign: "center" }}>
        Sign in with your company account.
      </Typography>

      {errors.root?.message ? (
        <Alert severity="error" role="alert">
          {errors.root.message}
        </Alert>
      ) : null}

      <ControlledTextField<LoginFormValues>
        name="email"
        label="Email"
        type="email"
        autoComplete="email"
        register={register}
        rules={{
          required: "Email is required.",
        }}
        errorMessage={errors.email?.message}
        fullWidth
      />

      <ControlledTextField<LoginFormValues>
        name="password"
        label="Password"
        type="password"
        autoComplete="current-password"
        register={register}
        rules={{
          required: "Password is required.",
        }}
        errorMessage={errors.password?.message}
        fullWidth
      />

      <Button type="submit" variant="contained" size="large" disabled={submitting} fullWidth>
        {submitting ? "Signing in..." : "Sign in"}
      </Button>
    </Stack>
  );
}

export default LoginPage;
