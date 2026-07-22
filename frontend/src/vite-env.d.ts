/// <reference types="vite/client" />

interface ImportMetaEnv {
  /** Base URL of the Django API (no trailing slash). */
  readonly VITE_API_URL?: string;
  /** Application title shown in the browser shell. */
  readonly VITE_APP_NAME?: string;
  /** HTTP request timeout in milliseconds for the Axios client. */
  readonly VITE_API_TIMEOUT_MS?: string;
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}
