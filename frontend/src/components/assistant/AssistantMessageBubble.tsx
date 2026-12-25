import PersonOutlinedIcon from "@mui/icons-material/PersonOutlined";
import SmartToyOutlinedIcon from "@mui/icons-material/SmartToyOutlined";
import Box from "@mui/material/Box";
import Chip from "@mui/material/Chip";
import Link from "@mui/material/Link";
import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";
import { Link as RouterLink } from "react-router-dom";

import { useAuth } from "@/context/AuthContext";
import { paths } from "@/routes/paths";
import type { ChatUiMessage } from "@/types/assistant";
import { splitAssistantBoldSegments } from "@/utils/assistantMessage";
import { parseAssistantTicketList } from "@/utils/parseAssistantTicketList";

import { AssistantTicketResultCards } from "./AssistantTicketResultCards";

type AssistantMessageBubbleProps = {
  message: ChatUiMessage;
};

function formatCitationLabel(source: string, section: string): string {
  const title = source.replace(/\.md$/i, "").replace(/_/g, " ");
  return section ? `${title} — ${section}` : title;
}

function ticketIdFromOutcome(message: ChatUiMessage): string | null {
  const ticket = message.operationOutcome?.ticket;
  if (!ticket || typeof ticket !== "object") {
    return null;
  }
  const id = ticket.id;
  return typeof id === "string" ? id : null;
}

function userInitials(firstName: string, lastName: string): string {
  return `${firstName?.[0] ?? ""}${lastName?.[0] ?? ""}`.toUpperCase() || "U";
}

function MessageBody({ content }: { content: string }) {
  const segments = splitAssistantBoldSegments(content);
  return (
    <Typography variant="body2" component="div" sx={{ whiteSpace: "pre-wrap", lineHeight: 1.55 }}>
      {segments.map((segment, index) =>
        segment.bold ? (
          <Box component="span" key={`b-${index}`} sx={{ fontWeight: 700 }}>
            {segment.text}
          </Box>
        ) : (
          <Box component="span" key={`t-${index}`}>
            {segment.text}
          </Box>
        ),
      )}
    </Typography>
  );
}

export function AssistantMessageBubble({ message }: AssistantMessageBubbleProps) {
  const isUser = message.role === "user";
  const { user } = useAuth();
  const ticketId = ticketIdFromOutcome(message);
  const ticketList = !isUser ? parseAssistantTicketList(message.content) : null;

  const avatar = isUser ? (
    <Box
      sx={{
        width: 28,
        height: 28,
        borderRadius: "50%",
        bgcolor: "secondary.main",
        color: "secondary.contrastText",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        flexShrink: 0,
        fontSize: 11,
        fontWeight: 700,
      }}
      aria-hidden
    >
      {user ? userInitials(user.first_name, user.last_name) : <PersonOutlinedIcon sx={{ fontSize: 16 }} />}
    </Box>
  ) : (
    <Box
      sx={{
        width: 28,
        height: 28,
        borderRadius: "50%",
        bgcolor: "primary.main",
        color: "primary.contrastText",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        flexShrink: 0,
      }}
      aria-hidden
    >
      <SmartToyOutlinedIcon sx={{ fontSize: 16 }} />
    </Box>
  );

  if (ticketList) {
    return (
      <Box sx={{ display: "flex", gap: 0.75, alignItems: "flex-start", width: "100%", py: 0.25 }}>
        {avatar}
        <Box sx={{ flex: 1, minWidth: 0 }}>
          <AssistantTicketResultCards intro={ticketList.intro} tickets={ticketList.tickets} />
        </Box>
      </Box>
    );
  }

  return (
    <Box
      sx={{
        display: "flex",
        justifyContent: isUser ? "flex-end" : "flex-start",
        gap: 0.75,
        alignItems: "flex-end",
        width: "100%",
        py: 0.25,
      }}
    >
      {!isUser ? avatar : null}

      <Box
        sx={{
          maxWidth: isUser ? "92%" : "100%",
          px: isUser ? 2 : 1.5,
          py: isUser ? 1 : 1.25,
          borderRadius: isUser ? 999 : 3,
          bgcolor: isUser ? "success.main" : "background.paper",
          color: isUser ? "success.contrastText" : "text.primary",
          border: isUser ? 0 : 1,
          borderColor: "divider",
          boxShadow: (t) =>
            isUser
              ? `0 4px 14px ${t.palette.mode === "light" ? "rgba(46, 125, 50, 0.35)" : "rgba(0,0,0,0.35)"}`
              : `0 1px 2px ${t.palette.mode === "light" ? "rgba(0,0,0,0.06)" : "rgba(0,0,0,0.25)"}`,
        }}
      >
        <MessageBody content={message.content} />

        {!isUser && message.error ? (
          <Typography variant="caption" color="warning.main" display="block" sx={{ mt: 0.75 }}>
            {message.error}
          </Typography>
        ) : null}

        {!isUser && message.citations && message.citations.length > 0 ? (
          <Stack direction="row" flexWrap="wrap" gap={0.5} sx={{ mt: 1 }}>
            {message.citations.map((citation) => (
              <Chip
                key={`${citation.source}-${citation.section}`}
                size="small"
                variant="outlined"
                label={formatCitationLabel(citation.source, citation.section)}
                sx={{ maxWidth: "100%", height: "auto", "& .MuiChip-label": { whiteSpace: "normal" } }}
              />
            ))}
          </Stack>
        ) : null}

        {!isUser && ticketId ? (
          <Link
            component={RouterLink}
            to={paths.ticketDetail(ticketId)}
            variant="caption"
            sx={{ display: "inline-block", mt: 0.75 }}
          >
            View ticket
          </Link>
        ) : null}
      </Box>

      {isUser ? avatar : null}
    </Box>
  );
}