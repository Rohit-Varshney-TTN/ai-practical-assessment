import { screen, waitFor, within } from "@testing-library/react";
import type { ComponentProps } from "react";
import { describe, expect, it, vi } from "vitest";

import { TicketFilters } from "@/components/tickets/TicketFilters";
import { renderWithProviders } from "@/test/render";
import { makeUser } from "@/test/factories";

const users = [
  makeUser({ id: "user-1", first_name: "Alice", last_name: "Anderson" }),
  makeUser({ id: "user-2", first_name: "Bob", last_name: "Brown" }),
];

function renderFilters(props: Partial<ComponentProps<typeof TicketFilters>> = {}) {
  const onFiltersChange = vi.fn();
  const onClearFilters = vi.fn();
  const onExport = vi.fn();
  const utils = renderWithProviders(
    <TicketFilters
      scope="all"
      onScopeChange={vi.fn()}
      filters={{}}
      hasActiveFilters={false}
      users={users}
      usersLoading={false}
      exporting={false}
      onFiltersChange={onFiltersChange}
      onClearFilters={onClearFilters}
      onExport={onExport}
      {...props}
    />,
  );
  return { onFiltersChange, onClearFilters, onExport, ...utils };
}

describe("TicketFilters", () => {
  it("renders the search inputs and filter controls", () => {
    renderFilters();

    expect(screen.getByRole("textbox", { name: "Title" })).toBeInTheDocument();
    expect(screen.getByRole("textbox", { name: "Description" })).toBeInTheDocument();
    expect(screen.getByRole("combobox", { name: "Status" })).toBeInTheDocument();
    expect(screen.getByRole("combobox", { name: "Priority" })).toBeInTheDocument();
    expect(screen.getByRole("combobox", { name: "Assignee" })).toBeInTheDocument();
  });

  it("reflects existing filter values from props", () => {
    renderFilters({ filters: { title: "printer" } });

    expect(screen.getByRole("textbox", { name: "Title" })).toHaveValue("printer");
  });

  it("emits a debounced title search change", async () => {
    const { user, onFiltersChange } = renderFilters();

    await user.type(screen.getByRole("textbox", { name: "Title" }), "bug");

    await waitFor(() => expect(onFiltersChange).toHaveBeenCalledWith({ title: "bug" }));
  });

  it("emits a status filter change", async () => {
    const { user, onFiltersChange } = renderFilters();

    await user.click(screen.getByRole("combobox", { name: "Status" }));
    await user.click(within(await screen.findByRole("listbox")).getByText("In Progress"));

    expect(onFiltersChange).toHaveBeenCalledWith({ status: "in_progress" });
  });

  it("emits a priority filter change", async () => {
    const { user, onFiltersChange } = renderFilters();

    await user.click(screen.getByRole("combobox", { name: "Priority" }));
    await user.click(within(await screen.findByRole("listbox")).getByText("Critical"));

    expect(onFiltersChange).toHaveBeenCalledWith({ priority: "critical" });
  });

  it("emits an assignee filter change using the loaded users", async () => {
    const { user, onFiltersChange } = renderFilters();

    await user.click(screen.getByRole("combobox", { name: "Assignee" }));
    await user.click(within(await screen.findByRole("listbox")).getByText("Bob Brown"));

    expect(onFiltersChange).toHaveBeenCalledWith({ assignedUser: "user-2" });
  });

  it("disables the clear button until filters are active", () => {
    renderFilters({ hasActiveFilters: false });

    expect(screen.getByRole("button", { name: "Clear" })).toBeDisabled();
  });

  it("clears filters when active", async () => {
    const { user, onClearFilters } = renderFilters({ hasActiveFilters: true });

    await user.click(screen.getByRole("button", { name: "Clear" }));

    expect(onClearFilters).toHaveBeenCalledTimes(1);
  });

  it("triggers CSV export on demand", async () => {
    const { user, onExport } = renderFilters();

    await user.click(screen.getByRole("button", { name: "Export CSV" }));

    expect(onExport).toHaveBeenCalledTimes(1);
  });

  it("shows a busy, disabled export button while exporting", () => {
    renderFilters({ exporting: true });

    expect(screen.getByRole("button", { name: "Exporting…" })).toBeDisabled();
  });

  it("switches list scope via the view toggle", async () => {
    const onScopeChange = vi.fn();
    const { user } = renderFilters({ onScopeChange });

    await user.click(screen.getByRole("button", { name: "My tickets" }));

    expect(onScopeChange).toHaveBeenCalledWith("mine");
  });

  it("disables the assignee filter while users are loading", () => {
    renderFilters({ usersLoading: true });

    expect(screen.getByRole("combobox", { name: "Assignee" })).toHaveAttribute(
      "aria-disabled",
      "true",
    );
  });
});
