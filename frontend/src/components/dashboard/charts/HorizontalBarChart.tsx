import Box from "@mui/material/Box";
import LinearProgress from "@mui/material/LinearProgress";
import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";

type BarItem = {
  id: string;
  label: string;
  value: number;
  color: string;
  subtitle?: string;
};

type HorizontalBarChartProps = {
  items: BarItem[];
  maxValue?: number;
};

export function HorizontalBarChart({ items, maxValue }: HorizontalBarChartProps) {
  const computedMax = maxValue ?? Math.max(...items.map((item) => item.value), 1);

  if (items.every((item) => item.value === 0)) {
    return (
      <Box sx={{ py: 4, textAlign: "center", color: "text.secondary" }}>
        <Typography variant="body2">No data</Typography>
      </Box>
    );
  }

  return (
    <Stack spacing={2}>
      {items.map((item) => {
        const pct = computedMax > 0 ? Math.round((item.value / computedMax) * 100) : 0;
        return (
          <Box key={item.id}>
            <Stack direction="row" justifyContent="space-between" sx={{ mb: 0.5 }}>
              <Typography variant="body2" sx={{ fontWeight: 600 }}>
                {item.label}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                {item.value}
                {item.subtitle ? ` · ${item.subtitle}` : ""}
              </Typography>
            </Stack>
            <LinearProgress
              variant="determinate"
              value={pct}
              sx={{
                height: 10,
                borderRadius: 999,
                bgcolor: "action.hover",
                "& .MuiLinearProgress-bar": {
                  borderRadius: 999,
                  backgroundColor: item.color,
                },
              }}
            />
          </Box>
        );
      })}
    </Stack>
  );
}