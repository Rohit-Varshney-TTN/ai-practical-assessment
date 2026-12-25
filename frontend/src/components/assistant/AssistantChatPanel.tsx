import AddCommentOutlinedIcon from "@mui/icons-material/AddCommentOutlined";
import CloseFullscreenOutlinedIcon from "@mui/icons-material/CloseFullscreenOutlined";
import CloseOutlinedIcon from "@mui/icons-material/CloseOutlined";
import ForumOutlinedIcon from "@mui/icons-material/ForumOutlined";
import HistoryOutlinedIcon from "@mui/icons-material/HistoryOutlined";
import OpenInFullOutlinedIcon from "@mui/icons-material/OpenInFullOutlined";
import RefreshOutlinedIcon from "@mui/icons-material/RefreshOutlined";
import SendRoundedIcon from "@mui/icons-material/SendRounded";
import Alert from "@mui/material/Alert";
import Box from "@mui/material/Box";
import Button from "@mui/material/Button";
import Chip from "@mui/material/Chip";
import CircularProgress from "@mui/material/CircularProgress";
import Divider from "@mui/material/Divider";
import Drawer from "@mui/material/Drawer";
import Fab from "@mui/material/Fab";
import IconButton from "@mui/material/IconButton";
import ListItemText from "@mui/material/ListItemText";
import Menu from "@mui/material/Menu";
import MenuItem from "@mui/material/MenuItem";
import Stack from "@mui/material/Stack";
import TextField from "@mui/material/TextField";
import Typography from "@mui/material/Typography";
import useMediaQuery from "@mui/material/useMediaQuery";
import { alpha, useTheme } from "@mui/material/styles";
import { useEffect, useMemo, useRef, useState, type ReactNode } from "react";

import { prepareAssistantThreadMessages } from "@/utils/assistantChatDisplay";

import { APP_TOP_BAR_HEIGHT } from "@/components/navigation/AppTopBar";
import { SIDEBAR_WIDTH } from "@/components/navigation/AppSidebar";
import { useAssistantChat } from "@/context/AssistantChatContext";

import { AssistantConversationSidebar } from "./AssistantConversationSidebar";
import { AssistantMessageBubble } from "./AssistantMessageBubble";
import { AssistantPendingOperationCard } from "./AssistantPendingOperationCard";

const DRAWER_WIDTH = 420;
const FLOAT_WIDTH = 460;

const SUGGESTED_PROMPTS = [
  "What is the SLA for P1 tickets?",
  "Show my open tickets",
  "Title: VPN login fails — Description: Cannot sign in since this morning — Priority: high",
] as const;

type AssistantChatPanelContentProps = {
  chat: ReturnType<typeof useAssistantChat>;
  allowMaximize: boolean;
};

function AssistantChatMainColumn({ chat }: { chat: ReturnType<typeof useAssistantChat> }) {
  const [draft, setDraft] = useState("");
  const bottomRef = useRef<HTMLDivElement | null>(null);
  const theme = useTheme();

  useEffect(() => {
    const node = bottomRef.current;
    if (node && typeof node.scrollIntoView === "function") {
      node.scrollIntoView({ behavior: "smooth" });
    }
  }, [chat.messages, chat.loading, chat.pendingOperation]);

  const handleSend = () => {
    if (!draft.trim() || chat.loading) {
      return;
    }
    const value = draft;
    setDraft("");
    void chat.sendMessage(value);
  };

  const disabledInput =
    chat.loading || chat.confirmLoading || chat.bootstrapping || !chat.assistantReady;

  const threadMessages = useMemo(
    () => prepareAssistantThreadMessages(chat.messages, chat.pendingOperation),
    [chat.messages, chat.pendingOperation],
  );

  return (
    <Box sx={{ display: "flex", flexDirection: "column", flex: 1, minHeight: 0, minWidth: 0 }}>
      <Box
        role="log"
        aria-live="polite"
        aria-relevant="additions"
        sx={{
          flex: 1,
          overflowY: "auto",
          px: { xs: 1.5, sm: 2 },
          py: 2,
          display: "flex",
          flexDirection: "column",
          gap: 1,
          bgcolor: (t) => (t.palette.mode === "light" ? "grey.50" : "background.default"),
        }}
      >
        <Box sx={{ width: "100%", maxWidth: chat.maximized ? 760 : "100%", mx: "auto" }}>
          {chat.bootstrapping ? (
            <Stack direction="row" spacing={1} alignItems="center" justifyContent="center" sx={{ py: 6 }}>
              <CircularProgress size={22} />
              <Typography variant="body2" color="text.secondary">
                Connecting…
              </Typography>
            </Stack>
          ) : null}

          {!chat.bootstrapping && chat.messages.length === 0 && !chat.loading ? (
            <Stack spacing={1.5} sx={{ py: 0.5 }}>
              <Stack direction="row" flexWrap="wrap" gap={1}>
                {SUGGESTED_PROMPTS.map((prompt) => {
                  const primaryAction = prompt === "Show my open tickets";
                  return (
                    <Chip
                      key={prompt}
                      label={prompt}
                      size="medium"
                      variant={primaryAction ? "filled" : "outlined"}
                      color={primaryAction ? "success" : "default"}
                      clickable
                      disabled={disabledInput}
                      onClick={() => void chat.sendMessage(prompt)}
                      sx={{
                        height: "auto",
                        py: 0.75,
                        px: 0.5,
                        borderRadius: 999,
                        fontWeight: primaryAction ? 600 : 500,
                        "& .MuiChip-label": { whiteSpace: "normal", px: 1 },
                      }}
                    />
                  );
                })}
              </Stack>
            </Stack>
          ) : null}

          {threadMessages.map((message) => (
            <AssistantMessageBubble key={message.id} message={message} />
          ))}

          {chat.loading ? (
            <Stack direction="row" spacing={1} alignItems="center" sx={{ py: 1 }}>
              <CircularProgress size={18} aria-label="Assistant is typing" />
              <Typography variant="caption" color="text.secondary">
                Assistant is thinking…
              </Typography>
            </Stack>
          ) : null}

          {chat.pendingOperation ? (
            <AssistantPendingOperationCard
              pending={chat.pendingOperation}
              loading={chat.confirmLoading}
              onApprove={() => void chat.resolvePending("approve")}
              onReject={() => void chat.resolvePending("reject")}
            />
          ) : null}
        </Box>
        <div ref={bottomRef} />
      </Box>

      {chat.error ? (
        <Box sx={{ px: 2, pb: 1 }}>
          <Alert
            severity="error"
            sx={{ borderRadius: 2 }}
            action={
              <Button color="inherit" size="small" onClick={chat.clearError}>
                Dismiss
              </Button>
            }
          >
            {chat.error}
          </Alert>
        </Box>
      ) : null}

      {!chat.assistantReady && chat.health && !chat.bootstrapping ? (
        <Box sx={{ px: 2, pb: 1 }}>
          <Alert severity="warning" sx={{ borderRadius: 2, py: 0.5 }}>
            Knowledge base not indexed — run ingest on the server.
          </Alert>
        </Box>
      ) : null}

      <Box
        component="form"
        onSubmit={(event) => {
          event.preventDefault();
          handleSend();
        }}
        sx={{
          px: 2,
          py: 1.5,
          borderTop: 1,
          borderColor: "divider",
          bgcolor: "background.paper",
        }}
      >
        <Box
          sx={{
            display: "flex",
            alignItems: "flex-end",
            gap: 0.5,
            p: 0.5,
            pl: 1.5,
            borderRadius: 3,
            border: 1,
            borderColor: "divider",
            bgcolor: (t) => (t.palette.mode === "light" ? "grey.50" : "background.default"),
            boxShadow: (t) => `0 1px 2px ${alpha(t.palette.common.black, 0.06)}`,
            maxWidth: chat.maximized ? 760 : "100%",
            mx: "auto",
          }}
        >
          <TextField
            fullWidth
            multiline
            maxRows={4}
            placeholder="Ask about policies or your tickets…"
            aria-label="Assistant message"
            value={draft}
            disabled={disabledInput}
            variant="standard"
            onChange={(event) => setDraft(event.target.value)}
            onKeyDown={(event) => {
              if (event.key === "Enter" && !event.shiftKey) {
                event.preventDefault();
                handleSend();
              }
            }}
            slotProps={{
              input: {
                disableUnderline: true,
                sx: { fontSize: 14, py: 0.75 },
              },
            }}
          />
          <IconButton
            type="submit"
            color="primary"
            disabled={disabledInput || !draft.trim()}
            aria-label="Send message"
            sx={{
              bgcolor: "primary.main",
              color: "primary.contrastText",
              "&:hover": { bgcolor: "primary.dark" },
              "&.Mui-disabled": { bgcolor: "action.disabledBackground" },
            }}
          >
            <SendRoundedIcon fontSize="small" />
          </IconButton>
        </Box>
      </Box>
    </Box>
  );
}

function AssistantChatPanelContent({ chat, allowMaximize }: AssistantChatPanelContentProps) {
  const [historyAnchor, setHistoryAnchor] = useState<null | HTMLElement>(null);
  const theme = useTheme();
  const isMdUp = useMediaQuery(theme.breakpoints.up("md"));
  const showSidebar = chat.maximized && isMdUp;

  const headerIconSx = { color: "inherit", opacity: 0.92 };

  return (
    <Box
      sx={{
        display: "flex",
        flexDirection: "column",
        flex: 1,
        minHeight: 0,
        overflow: "hidden",
      }}
    >
      <Box
        sx={{
          px: 2,
          py: 1.5,
          display: "flex",
          alignItems: "center",
          gap: 0.5,
          bgcolor: "primary.dark",
          color: "primary.contrastText",
        }}
      >
        <ForumOutlinedIcon fontSize="small" sx={{ mr: 0.5 }} />
        <Typography variant="subtitle1" sx={{ flex: 1, fontWeight: 700 }}>
          Support Assistant
        </Typography>
        <IconButton size="small" sx={headerIconSx} aria-label="Recent conversations" onClick={(e) => setHistoryAnchor(e.currentTarget)}>
          <HistoryOutlinedIcon fontSize="small" />
        </IconButton>
        <IconButton size="small" sx={headerIconSx} aria-label="Start new conversation" onClick={chat.startNewConversation}>
          <AddCommentOutlinedIcon fontSize="small" />
        </IconButton>
        <IconButton size="small" sx={headerIconSx} aria-label="Refresh assistant" onClick={() => void chat.bootstrap(true)}>
          <RefreshOutlinedIcon fontSize="small" />
        </IconButton>
        {allowMaximize ? (
          <IconButton
            size="small"
            sx={headerIconSx}
            aria-label={chat.maximized ? "Restore chat panel" : "Maximize chat panel"}
            onClick={chat.toggleMaximizePanel}
          >
            {chat.maximized ? (
              <CloseFullscreenOutlinedIcon fontSize="small" />
            ) : (
              <OpenInFullOutlinedIcon fontSize="small" />
            )}
          </IconButton>
        ) : null}
        <IconButton size="small" sx={headerIconSx} aria-label="Close assistant" onClick={chat.minimizePanel}>
          <CloseOutlinedIcon fontSize="small" />
        </IconButton>
      </Box>

      <Menu
        anchorEl={historyAnchor}
        open={Boolean(historyAnchor)}
        onClose={() => setHistoryAnchor(null)}
        slotProps={{ paper: { sx: { width: 320, maxHeight: 360, borderRadius: 2 } } }}
      >
        <MenuItem disabled>
          <ListItemText primary="Recent chats" secondary="Select to resume" />
        </MenuItem>
        <Divider />
        {chat.conversations.length === 0 ? (
          <MenuItem disabled>
            <ListItemText primary="No saved conversations yet" />
          </MenuItem>
        ) : (
          chat.conversations.map((item) => (
            <MenuItem
              key={item.id}
              selected={item.id === chat.conversationId}
              onClick={() => {
                setHistoryAnchor(null);
                void chat.loadConversation(item.id);
              }}
            >
              <ListItemText
                primary={item.title || "Conversation"}
                secondary={new Date(item.updated_at).toLocaleString()}
              />
              <IconButton
                size="small"
                edge="end"
                aria-label="Delete conversation"
                onClick={(event) => {
                  event.stopPropagation();
                  void chat.removeConversation(item.id);
                }}
              >
                <CloseOutlinedIcon fontSize="inherit" />
              </IconButton>
            </MenuItem>
          ))
        )}
      </Menu>

      <Box sx={{ display: "flex", flex: 1, minHeight: 0 }}>
        {showSidebar ? (
          <AssistantConversationSidebar
            conversations={chat.conversations}
            activeConversationId={chat.conversationId}
            onSelect={(id) => void chat.loadConversation(id)}
            onDelete={(id) => void chat.removeConversation(id)}
          />
        ) : null}
        <AssistantChatMainColumn chat={chat} />
      </Box>
    </Box>
  );
}

function FixedAssistantShell({
  children,
  maximized,
}: {
  children: ReactNode;
  maximized: boolean;
}) {
  if (maximized) {
    return (
      <Box
        sx={{
          position: "fixed",
          zIndex: (t) => t.zIndex.drawer,
          top: APP_TOP_BAR_HEIGHT,
          left: { xs: 0, lg: SIDEBAR_WIDTH },
          right: 0,
          bottom: 0,
          display: { xs: "none", lg: "flex" },
          flexDirection: "column",
          bgcolor: "background.paper",
          boxShadow: (t) => `0 0 48px ${alpha(t.palette.common.black, 0.14)}`,
        }}
      >
        {children}
      </Box>
    );
  }

  return (
    <Box
      sx={{
        position: "fixed",
        zIndex: (t) => t.zIndex.drawer + 1,
        right: { xs: 12, sm: 24 },
        bottom: { xs: 12, sm: 24 },
        width: { xs: "calc(100% - 24px)", sm: FLOAT_WIDTH },
        maxWidth: FLOAT_WIDTH,
        height: {
          xs: `calc(100vh - ${APP_TOP_BAR_HEIGHT + 24}px)`,
          sm: `min(720px, calc(100vh - ${APP_TOP_BAR_HEIGHT + 48}px))`,
        },
        display: { xs: "none", lg: "flex" },
        flexDirection: "column",
        borderRadius: 4,
        overflow: "hidden",
        bgcolor: "background.paper",
        border: 1,
        borderColor: "divider",
        boxShadow: (t) => `0 16px 48px ${alpha(t.palette.common.black, 0.2)}`,
      }}
    >
      {children}
    </Box>
  );
}

export function AssistantChatWidget() {
  const theme = useTheme();
  const isDocked = useMediaQuery(theme.breakpoints.up("lg"));
  const chat = useAssistantChat();

  useEffect(() => {
    if (isDocked || chat.open) {
      void chat.bootstrap();
    }
  }, [chat.bootstrap, isDocked, chat.open]);

  useEffect(() => {
    if (!isDocked && chat.maximized) {
      chat.setPanelLayout("compact");
    }
  }, [isDocked, chat.maximized, chat.setPanelLayout]);

  return (
    <>
      {!chat.open ? (
        <Fab
          color="primary"
          aria-label="Open support assistant"
          onClick={chat.openPanel}
          sx={{
            position: "fixed",
            right: { xs: 16, md: 24 },
            bottom: { xs: 16, md: 24 },
            zIndex: (t) => t.zIndex.speedDial,
            boxShadow: 4,
          }}
        >
          <ForumOutlinedIcon />
        </Fab>
      ) : null}

      {!isDocked && chat.open ? (
        <Drawer
          anchor="right"
          open={chat.open}
          onClose={chat.closePanel}
          slotProps={{
            backdrop: { sx: { bgcolor: (t) => alpha(t.palette.common.black, 0.35) } },
          }}
          PaperProps={{
            sx: {
              width: { xs: "100%", sm: DRAWER_WIDTH },
              maxWidth: "100%",
              display: "flex",
              flexDirection: "column",
            },
          }}
        >
          <AssistantChatPanelContent chat={chat} allowMaximize={false} />
        </Drawer>
      ) : null}

      {isDocked && chat.open ? (
        <FixedAssistantShell maximized={chat.maximized}>
          <AssistantChatPanelContent chat={chat} allowMaximize />
        </FixedAssistantShell>
      ) : null}
    </>
  );
}