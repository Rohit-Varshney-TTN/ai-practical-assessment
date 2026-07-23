const ACCESS_TOKEN_KEY = "support_tickets_access_token";
const REFRESH_TOKEN_KEY = "support_tickets_refresh_token";

function readItem(key: string): string | null {
  try {
    return sessionStorage.getItem(key);
  } catch {
    return null;
  }
}

function writeItem(key: string, value: string): void {
  try {
    sessionStorage.setItem(key, value);
  } catch {
    // Ignore storage failures (e.g. private browsing restrictions).
  }
}

function removeItem(key: string): void {
  try {
    sessionStorage.removeItem(key);
  } catch {
    // Ignore storage failures.
  }
}

export function getAccessToken(): string | null {
  return readItem(ACCESS_TOKEN_KEY);
}

export function getRefreshToken(): string | null {
  return readItem(REFRESH_TOKEN_KEY);
}

export function setAccessToken(accessToken: string): void {
  writeItem(ACCESS_TOKEN_KEY, accessToken);
}

export function setRefreshToken(refreshToken: string): void {
  writeItem(REFRESH_TOKEN_KEY, refreshToken);
}

export function setTokens({ access, refresh }: { access: string; refresh: string }): void {
  setAccessToken(access);
  setRefreshToken(refresh);
}

export function clearTokens(): void {
  removeItem(ACCESS_TOKEN_KEY);
  removeItem(REFRESH_TOKEN_KEY);
}

export function hasStoredSession(): boolean {
  return Boolean(getAccessToken() || getRefreshToken());
}
