import { describe, expect, it } from "vitest";

import { buildTicketApiParams, parseTicketListParams } from "@/utils/ticketListParams";

describe("parseTicketListParams", () => {
  it("defaults scope to all when omitted or unknown", () => {
    expect(parseTicketListParams(new URLSearchParams()).scope).toBe("all");
    expect(parseTicketListParams(new URLSearchParams("scope=team")).scope).toBe("all");
  });

  it("parses mine scope from the query string", () => {
    expect(parseTicketListParams(new URLSearchParams("scope=mine")).scope).toBe("mine");
  });
});

describe("buildTicketApiParams", () => {
  it("omits scope for the default all view", () => {
    expect(buildTicketApiParams({ scope: "all" })).not.toHaveProperty("scope");
  });

  it("sends scope=mine when requested", () => {
    expect(buildTicketApiParams({ scope: "mine" }).scope).toBe("mine");
  });

  it("can omit scope for creator-only export requests", () => {
    expect(
      buildTicketApiParams({ scope: "mine", title: "vpn" }, { includeScope: false }),
    ).not.toHaveProperty("scope");
    expect(
      buildTicketApiParams({ scope: "mine", title: "vpn" }, { includeScope: false }).title,
    ).toBe("vpn");
  });
});