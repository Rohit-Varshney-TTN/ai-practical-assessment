import type { UserSummary } from "@/types/user";

export interface Comment {
  id: string;
  ticket_id: string;
  message: string;
  created_by: UserSummary;
  created_at: string;
}
