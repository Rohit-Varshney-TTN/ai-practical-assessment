export type PageNotice = {
  severity: "success" | "error" | "info" | "warning";
  message: string;
};

export type PageLocationState = {
  pageNotice?: PageNotice;
};
