import { postRefresh } from "@/services/auth/authApi";
import {
  clearTokens,
  getRefreshToken,
  setAccessToken,
  setRefreshToken,
} from "@/services/auth/tokenStorage";

let refreshPromise: Promise<string> | null = null;

export async function refreshAccessToken(): Promise<string> {
  if (refreshPromise) {
    return refreshPromise;
  }

  const refresh = getRefreshToken();
  if (!refresh) {
    clearTokens();
    throw new Error("No refresh token available.");
  }

  refreshPromise = (async () => {
    const response = await postRefresh(refresh);
    setAccessToken(response.access);
    if (response.refresh) {
      setRefreshToken(response.refresh);
    }
    return response.access;
  })();

  try {
    return await refreshPromise;
  } finally {
    refreshPromise = null;
  }
}
