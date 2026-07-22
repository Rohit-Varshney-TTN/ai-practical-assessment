import { setupServer } from "msw/node";

import { handlers } from "@/test/handlers";

/** Shared MSW server used across the whole test suite. */
export const server = setupServer(...handlers);
