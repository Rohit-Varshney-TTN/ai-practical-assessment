import { screen } from "@testing-library/react";
import Button from "@mui/material/Button";
import { describe, expect, it } from "vitest";

import { EmptyState } from "@/components/ui/EmptyState";
import { renderWithProviders } from "@/test/render";

describe("EmptyState", () => {
  it("renders only the title when no description or action is provided", () => {
    renderWithProviders(<EmptyState title="No comments yet" />);

    expect(screen.getByText("No comments yet")).toBeInTheDocument();
    expect(screen.queryByRole("button")).not.toBeInTheDocument();
  });

  it("renders the description and action when provided", () => {
    renderWithProviders(
      <EmptyState
        title="No tickets found"
        description="Try adjusting your filters."
        action={<Button>Clear filters</Button>}
      />,
    );

    expect(screen.getByText("Try adjusting your filters.")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Clear filters" })).toBeInTheDocument();
  });
});
