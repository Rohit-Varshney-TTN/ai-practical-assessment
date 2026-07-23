import { screen, waitFor } from "@testing-library/react";
import { delay, http, HttpResponse } from "msw";
import { describe, expect, it } from "vitest";

import { CommentsSection } from "@/components/tickets/comments/CommentsSection";
import { makeComment, makeUser, paginate } from "@/test/factories";
import { apiUrl, errorBody } from "@/test/handlers";
import { renderWithProviders } from "@/test/render";
import { server } from "@/test/server";

const commentsUrl = apiUrl("/api/v1/tickets/:ticketId/comments/");

describe("CommentsSection", () => {
  it("shows the loading skeleton before comments resolve", async () => {
    server.use(
      http.get(commentsUrl, async () => {
        await delay(50);
        return HttpResponse.json(paginate([]));
      }),
    );

    renderWithProviders(<CommentsSection ticketId="ticket-1" />, { authenticated: true });

    expect(screen.queryByRole("button", { name: "Post comment" })).not.toBeInTheDocument();
    expect(await screen.findByRole("button", { name: "Post comment" })).toBeInTheDocument();
  });

  it("renders the empty state when there are no comments", async () => {
    renderWithProviders(<CommentsSection ticketId="ticket-1" />, { authenticated: true });

    expect(await screen.findByText("No comments yet")).toBeInTheDocument();
  });

  it("renders existing comments in chronological order", async () => {
    server.use(
      http.get(commentsUrl, () =>
        HttpResponse.json(
          paginate([
            makeComment({
              id: "c2",
              message: "Second message",
              created_at: "2026-01-11T12:00:00Z",
              created_by: makeUser({ first_name: "Bob", last_name: "Brown" }),
            }),
            makeComment({
              id: "c1",
              message: "First message",
              created_at: "2026-01-11T09:00:00Z",
              created_by: makeUser({ first_name: "Alice", last_name: "Anderson" }),
            }),
          ]),
        ),
      ),
    );

    renderWithProviders(<CommentsSection ticketId="ticket-1" />, { authenticated: true });

    const first = await screen.findByText("First message");
    const second = screen.getByText("Second message");
    expect(first.compareDocumentPosition(second)).toBe(
      Node.DOCUMENT_POSITION_FOLLOWING,
    );
    expect(screen.getByText("Alice Anderson")).toBeInTheDocument();
  });

  it("posts a new comment and shows a success message", async () => {
    const { user } = renderWithProviders(<CommentsSection ticketId="ticket-1" />, {
      authenticated: true,
    });

    await screen.findByText("No comments yet");

    const input = screen.getByRole("textbox", { name: /add a comment/i });
    await user.type(input, "Looking into it.");
    await user.click(screen.getByRole("button", { name: "Post comment" }));

    expect(await screen.findByText("Comment posted successfully.")).toBeInTheDocument();
    expect(screen.getByText("Looking into it.")).toBeInTheDocument();
    await waitFor(() => expect(input).toHaveValue(""));
  });

  it("validates that a comment message is required", async () => {
    const { user } = renderWithProviders(<CommentsSection ticketId="ticket-1" />, {
      authenticated: true,
    });

    await screen.findByText("No comments yet");
    await user.click(screen.getByRole("button", { name: "Post comment" }));

    expect(await screen.findByText("This field may not be blank.")).toBeInTheDocument();
    expect(screen.queryByText("Comment posted successfully.")).not.toBeInTheDocument();
  });

  it("surfaces a load error with a retry that recovers", async () => {
    server.use(
      http.get(commentsUrl, () =>
        HttpResponse.json(errorBody("SERVER_ERROR", "Boom."), { status: 500 }),
      ),
    );

    const { user } = renderWithProviders(<CommentsSection ticketId="ticket-1" />, {
      authenticated: true,
    });

    expect(await screen.findByText("Unable to load comments")).toBeInTheDocument();

    server.use(http.get(commentsUrl, () => HttpResponse.json(paginate([]))));
    await user.click(screen.getByRole("button", { name: "Retry" }));

    expect(await screen.findByText("No comments yet")).toBeInTheDocument();
  });

  it("shows a field error when submitting a comment fails", async () => {
    const { user } = renderWithProviders(<CommentsSection ticketId="ticket-1" />, {
      authenticated: true,
    });

    await screen.findByText("No comments yet");

    server.use(
      http.post(commentsUrl, () =>
        HttpResponse.json(
          errorBody("VALIDATION_ERROR", "Validation failed.", [
            { field: "message", message: "This comment is not allowed." },
          ]),
          { status: 422 },
        ),
      ),
    );

    await user.type(screen.getByRole("textbox", { name: /add a comment/i }), "spammy");
    await user.click(screen.getByRole("button", { name: "Post comment" }));

    expect(await screen.findByText("This comment is not allowed.")).toBeInTheDocument();
    expect(screen.queryByText("Comment posted successfully.")).not.toBeInTheDocument();
  });
});
