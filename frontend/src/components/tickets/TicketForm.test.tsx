import { screen, waitFor, within } from "@testing-library/react";
import type { ComponentProps } from "react";
import { describe, expect, it, vi } from "vitest";

import { TicketForm } from "@/components/tickets/TicketForm";
import { renderWithProviders } from "@/test/render";
import { makeUser } from "@/test/factories";
import { ApiError } from "@/utils/apiError";
import type { TicketFormValues } from "@/types/ticketForm";

const users = [
  makeUser({ id: "user-1", first_name: "Alice", last_name: "Anderson" }),
  makeUser({ id: "user-2", first_name: "Bob", last_name: "Brown" }),
];

function renderForm(props: Partial<ComponentProps<typeof TicketForm>> = {}) {
  const onSubmit = vi.fn();
  const onCancel = vi.fn();
  const utils = renderWithProviders(
    <TicketForm
      mode="create"
      users={users}
      onSubmit={onSubmit}
      onCancel={onCancel}
      {...props}
    />,
  );
  return { onSubmit, onCancel, ...utils };
}

describe("TicketForm", () => {
  it("renders all fields with the create submit label", () => {
    renderForm();

    expect(screen.getByRole("textbox", { name: /title/i })).toBeInTheDocument();
    expect(screen.getByRole("textbox", { name: /description/i })).toBeInTheDocument();
    expect(screen.getByRole("combobox", { name: "Priority" })).toBeInTheDocument();
    expect(screen.getByRole("combobox", { name: "Assignee" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Create ticket" })).toBeInTheDocument();
  });

  it("uses the edit submit label in edit mode", () => {
    renderForm({ mode: "edit" });

    expect(screen.getByRole("button", { name: "Save changes" })).toBeInTheDocument();
  });

  it("blocks submission and shows validation errors when required fields are blank", async () => {
    const { user, onSubmit } = renderForm();

    await user.click(screen.getByRole("button", { name: "Create ticket" }));

    expect(await screen.findAllByText("This field may not be blank.")).toHaveLength(2);
    expect(onSubmit).not.toHaveBeenCalled();
  });

  it("submits the entered values when the form is valid", async () => {
    const { user, onSubmit } = renderForm();

    await user.type(screen.getByRole("textbox", { name: /title/i }), "Cannot log in");
    await user.type(
      screen.getByRole("textbox", { name: /description/i }),
      "The login button does nothing.",
    );

    await user.click(screen.getByRole("button", { name: "Create ticket" }));

    await waitFor(() => expect(onSubmit).toHaveBeenCalledTimes(1));
    expect(onSubmit).toHaveBeenCalledWith<[TicketFormValues]>({
      title: "Cannot log in",
      description: "The login button does nothing.",
      priority: "medium",
      assignedUserId: "",
    });
  });

  it("lets the user pick an assignee from the dropdown", async () => {
    const { user, onSubmit } = renderForm();

    await user.type(screen.getByRole("textbox", { name: /title/i }), "Title");
    await user.type(screen.getByRole("textbox", { name: /description/i }), "Description");

    await user.click(screen.getByRole("combobox", { name: "Assignee" }));
    const listbox = await screen.findByRole("listbox");
    await user.click(within(listbox).getByText("Bob Brown"));

    await user.click(screen.getByRole("button", { name: "Create ticket" }));

    await waitFor(() =>
      expect(onSubmit).toHaveBeenCalledWith(expect.objectContaining({ assignedUserId: "user-2" })),
    );
  });

  it("maps server-side field errors onto the matching input", async () => {
    renderForm({
      serverError: new ApiError("Validation failed.", {
        code: "VALIDATION_ERROR",
        status: 422,
        details: [{ field: "title", message: "Title already exists." }],
      }),
    });

    expect(await screen.findByText("Title already exists.")).toBeInTheDocument();
  });

  it("shows a root-level alert for non-field server errors", async () => {
    renderForm({
      serverError: new ApiError("Bad request.", {
        code: "VALIDATION_ERROR",
        status: 422,
        details: [{ field: "non_field_errors", message: "Something is off." }],
      }),
    });

    expect(await screen.findByText("Something is off.")).toBeInTheDocument();
  });

  it("warns when the assignee list failed to load", () => {
    renderForm({ usersErrorMessage: "Unable to load users." });

    expect(screen.getByText(/unable to load users\./i)).toBeInTheDocument();
  });

  it("disables inputs and shows a saving label while submitting", () => {
    renderForm({ submitting: true });

    expect(screen.getByRole("button", { name: "Saving..." })).toBeDisabled();
    expect(screen.getByRole("textbox", { name: /title/i })).toBeDisabled();
  });

  it("cancels immediately when the form is pristine", async () => {
    const { user, onCancel } = renderForm();

    await user.click(screen.getByRole("button", { name: "Cancel" }));

    expect(onCancel).toHaveBeenCalledTimes(1);
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
  });

  it("confirms before discarding unsaved changes", async () => {
    const { user, onCancel } = renderForm();

    await user.type(screen.getByRole("textbox", { name: /title/i }), "Draft");
    await user.click(screen.getByRole("button", { name: "Cancel" }));

    const dialog = await screen.findByRole("dialog");
    expect(dialog).toHaveTextContent("Discard changes?");
    expect(onCancel).not.toHaveBeenCalled();

    await user.click(within(dialog).getByRole("button", { name: "Leave" }));
    expect(onCancel).toHaveBeenCalledTimes(1);
  });
});
