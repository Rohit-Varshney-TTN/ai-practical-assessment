import type { ReactNode } from "react";
import FormControl from "@mui/material/FormControl";
import FormHelperText from "@mui/material/FormHelperText";
import InputLabel from "@mui/material/InputLabel";
import MenuItem from "@mui/material/MenuItem";
import Select, { type SelectProps } from "@mui/material/Select";
import {
  Controller,
  type Control,
  type FieldPath,
  type FieldValues,
  type RegisterOptions,
} from "react-hook-form";

type ControlledSelectFieldProps<T extends FieldValues> = {
  name: FieldPath<T>;
  control: Control<T>;
  label: string;
  rules?: RegisterOptions<T, FieldPath<T>>;
  disabled?: boolean;
  children: ReactNode;
} & Omit<SelectProps, "name" | "value" | "onChange" | "onBlur" | "ref" | "error">;

export function ControlledSelectField<T extends FieldValues>({
  name,
  control,
  label,
  rules,
  disabled,
  children,
  ...selectProps
}: ControlledSelectFieldProps<T>) {
  const labelId = `${String(name)}-label`;

  return (
    <Controller
      name={name}
      control={control}
      rules={rules}
      render={({ field, fieldState }) => (
        <FormControl fullWidth error={Boolean(fieldState.error)} disabled={disabled}>
          <InputLabel id={labelId}>{label}</InputLabel>
          <Select
            {...field}
            {...selectProps}
            labelId={labelId}
            label={label}
            value={field.value ?? ""}
          >
            {children}
          </Select>
          {fieldState.error ? (
            <FormHelperText>{fieldState.error.message}</FormHelperText>
          ) : null}
        </FormControl>
      )}
    />
  );
}

type SelectMenuItem = {
  value: string;
  label: string;
};

type ControlledSelectOptionsFieldProps<T extends FieldValues> = Omit<
  ControlledSelectFieldProps<T>,
  "children"
> & {
  options: readonly SelectMenuItem[];
  emptyOption?: SelectMenuItem;
};

export function ControlledSelectOptionsField<T extends FieldValues>({
  options,
  emptyOption,
  ...props
}: ControlledSelectOptionsFieldProps<T>) {
  return (
    <ControlledSelectField {...props}>
      {emptyOption ? (
        <MenuItem value={emptyOption.value}>{emptyOption.label}</MenuItem>
      ) : null}
      {options.map((option) => (
        <MenuItem key={option.value} value={option.value}>
          {option.label}
        </MenuItem>
      ))}
    </ControlledSelectField>
  );
}
