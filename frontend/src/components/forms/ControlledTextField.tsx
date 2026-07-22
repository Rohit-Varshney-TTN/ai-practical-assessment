import TextField, { type TextFieldProps } from "@mui/material/TextField";
import {
  type FieldPath,
  type FieldValues,
  type RegisterOptions,
  type UseFormRegister,
} from "react-hook-form";

type ControlledTextFieldProps<T extends FieldValues> = {
  name: FieldPath<T>;
  register: UseFormRegister<T>;
  rules?: RegisterOptions<T, FieldPath<T>>;
  errorMessage?: string;
} & Omit<TextFieldProps, "name" | "error" | "helperText">;

export function ControlledTextField<T extends FieldValues>({
  name,
  register,
  rules,
  errorMessage,
  ...textFieldProps
}: ControlledTextFieldProps<T>) {
  return (
    <TextField
      {...register(name, rules)}
      {...textFieldProps}
      error={Boolean(errorMessage)}
      helperText={errorMessage}
    />
  );
}
