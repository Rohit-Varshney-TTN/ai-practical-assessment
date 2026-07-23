import type { UserSummary } from "@/types/user";

export type AuthTokens = {
  access: string;
  refresh: string;
};

export type LoginCredentials = {
  email: string;
  password: string;
};

export type LoginResponse = AuthTokens & {
  user: UserSummary;
};

export type RefreshResponse = {
  access: string;
  refresh?: string;
};
