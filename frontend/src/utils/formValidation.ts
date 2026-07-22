import {
  COMMENT_MAX_LENGTH,
  DESCRIPTION_MAX_LENGTH,
  TITLE_MAX_LENGTH,
} from "@/constants/validation";

export function normalizeWhitespace(value: string): string {
  return value.replace(/\s+/g, " ").trim();
}

export function validateRequiredText(value: string): string | true {
  if (!normalizeWhitespace(value)) {
    return "This field may not be blank.";
  }

  return true;
}

export function validateMaxLength(
  value: string,
  maxLength: number,
): string | true {
  if (value.length > maxLength) {
    return `Ensure this field has no more than ${maxLength} characters.`;
  }

  return true;
}

export function validateTitle(value: string): string | true {
  const required = validateRequiredText(value);
  if (required !== true) {
    return required;
  }

  return validateMaxLength(normalizeWhitespace(value), TITLE_MAX_LENGTH);
}

export function validateDescription(value: string): string | true {
  const required = validateRequiredText(value);
  if (required !== true) {
    return required;
  }

  return validateMaxLength(normalizeWhitespace(value), DESCRIPTION_MAX_LENGTH);
}

export function validateCommentMessage(value: string): string | true {
  const required = validateRequiredText(value);
  if (required !== true) {
    return required;
  }

  return validateMaxLength(normalizeWhitespace(value), COMMENT_MAX_LENGTH);
}
