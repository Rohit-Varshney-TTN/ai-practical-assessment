import { screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { ConfirmDialog } from "@/components/ui/ConfirmDialog";
import { renderWithProviders } from "@/test/render";

const baseProps = {
  title: "Discard changes?",
  description: "You have unsaved changes.",
  onConfirm: vi.fn(),
  onCancel: vi.fn(),
};

describe("ConfirmDialog", () => {
  it("does not render dialog content while closed", () => {
    renderWithProviders(<ConfirmDialog {...baseProps} open={false} />);

    expect(screen.queryByText("Discard changes?")).not.toBeInTheDocument();
  });

  it("renders title, description and labelled buttons when open", () => {
    renderWithProviders(
      <ConfirmDialog
        {...baseProps}
        open
        confirmLabel="Leave"
        cancelLabel="Stay"
      />,
    );

    const dialog = screen.getByRole("dialog");
    expect(dialog).toHaveAccessibleName("Discard changes?");
    expect(screen.getByText("You have unsaved changes.")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Leave" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Stay" })).toBeInTheDocument();
  });

  it("calls onConfirm and onCancel via their respective buttons", async () => {
    const onConfirm = vi.fn();
    const onCancel = vi.fn();
    const { user } = renderWithProviders(
      <ConfirmDialog
        {...baseProps}
        open
        confirmLabel="Leave"
        cancelLabel="Stay"
        onConfirm={onConfirm}
        onCancel={onCancel}
      />,
    );

    await user.click(screen.getByRole("button", { name: "Leave" }));
    expect(onConfirm).toHaveBeenCalledTimes(1);

    await user.click(screen.getByRole("button", { name: "Stay" }));
    expect(onCancel).toHaveBeenCalledTimes(1);
  });
});
