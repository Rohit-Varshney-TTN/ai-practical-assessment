import DeleteOutlinedIcon from "@mui/icons-material/DeleteOutlined";
import Box from "@mui/material/Box";
import IconButton from "@mui/material/IconButton";
import List from "@mui/material/List";
import ListItemButton from "@mui/material/ListItemButton";
import ListItemText from "@mui/material/ListItemText";
import Typography from "@mui/material/Typography";

import type { AssistantConversationSummary } from "@/types/assistant";

type AssistantConversationSidebarProps = {
  conversations: AssistantConversationSummary[];
  activeConversationId: string | null;
  onSelect: (id: string) => void;
  onDelete: (id: string) => void;
};

export function AssistantConversationSidebar({
  conversations,
  activeConversationId,
  onSelect,
  onDelete,
}: AssistantConversationSidebarProps) {
  return (
    <Box
      sx={{
        width: 148,
        flexShrink: 0,
        borderRight: 1,
        borderColor: "divider",
        bgcolor: "background.paper",
        display: "flex",
        flexDirection: "column",
        minHeight: 0,
        overflow: "hidden",
      }}
    >
      <Box sx={{ px: 1.25, py: 1, borderBottom: 1, borderColor: "divider" }}>
        <Typography variant="caption" color="text.secondary" fontWeight={700}>
          Chats
        </Typography>
      </Box>
      <List dense disablePadding sx={{ overflow: "hidden", flex: 1, py: 0.5 }}>
        {conversations.length === 0 ? (
          <Typography variant="caption" color="text.secondary" sx={{ px: 1.25, py: 1, display: "block" }}>
            No saved chats yet.
          </Typography>
        ) : (
          conversations.map((item) => {
            const selected = item.id === activeConversationId;
            return (
              <ListItemButton
                key={item.id}
                selected={selected}
                onClick={() => onSelect(item.id)}
                sx={{
                  alignItems: "flex-start",
                  py: 0.75,
                  borderRadius: 1,
                  mx: 0.5,
                }}
              >
                <ListItemText
                  primary={item.title || "Chat"}
                  secondary={new Date(item.updated_at).toLocaleDateString()}
                  primaryTypographyProps={{ noWrap: true, fontSize: 12, fontWeight: selected ? 700 : 500 }}
                  secondaryTypographyProps={{ fontSize: 10 }}
                />
                <IconButton
                  size="small"
                  aria-label="Delete chat"
                  onClick={(event) => {
                    event.stopPropagation();
                    onDelete(item.id);
                  }}
                  sx={{ mt: -0.25 }}
                >
                  <DeleteOutlinedIcon fontSize="inherit" />
                </IconButton>
              </ListItemButton>
            );
          })
        )}
      </List>
    </Box>
  );
}