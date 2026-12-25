import Box from "@mui/material/Box";
import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";

type DonutSlice = {
  id: string;
  label: string;
  value: number;
  color: string;
};

type DonutChartProps = {
  slices: DonutSlice[];
  centerLabel?: string;
  centerValue?: string;
};

export function DonutChart({ slices, centerLabel, centerValue }: DonutChartProps) {
  const total = slices.reduce((sum, slice) => sum + slice.value, 0);
  const radius = 54;
  const circumference = 2 * Math.PI * radius;
  let offset = 0;

  if (total <= 0) {
    return (
      <Box sx={{ py: 6, textAlign: "center", color: "text.secondary" }}>
        <Typography variant="body2">No tickets in range</Typography>
      </Box>
    );
  }

  return (
    <Stack
      direction={{ xs: "column", sm: "row" }}
      spacing={3}
      alignItems="center"
      sx={{ width: "100%" }}
    >
      <Box sx={{ position: "relative", width: 160, height: 160, flexShrink: 0 }}>
        <svg width="160" height="160" viewBox="0 0 160 160" role="img" aria-label="Status breakdown">
          <g transform="rotate(-90 80 80)">
            {slices.map((slice) => {
              const fraction = slice.value / total;
              const dash = fraction * circumference;
              const circle = (
                <circle
                  key={slice.id}
                  cx="80"
                  cy="80"
                  r={radius}
                  fill="transparent"
                  stroke={slice.color}
                  strokeWidth="18"
                  strokeDasharray={`${dash} ${circumference - dash}`}
                  strokeDashoffset={-offset}
                />
              );
              offset += dash;
              return circle;
            })}
          </g>
        </svg>
        <Box
          sx={{
            position: "absolute",
            inset: 0,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            justifyContent: "center",
            textAlign: "center",
            px: 2,
          }}
        >
          {centerValue ? (
            <Typography variant="h6" sx={{ fontWeight: 700, lineHeight: 1.1 }}>
              {centerValue}
            </Typography>
          ) : null}
          {centerLabel ? (
            <Typography variant="caption" color="text.secondary">
              {centerLabel}
            </Typography>
          ) : null}
        </Box>
      </Box>

      <Stack spacing={1} sx={{ flex: 1, width: "100%" }}>
        {slices.map((slice) => {
          const pct = total > 0 ? Math.round((slice.value / total) * 100) : 0;
          return (
            <Stack
              key={slice.id}
              direction="row"
              justifyContent="space-between"
              alignItems="center"
              spacing={1}
            >
              <Stack direction="row" spacing={1} alignItems="center" sx={{ minWidth: 0 }}>
                <Box sx={{ width: 10, height: 10, borderRadius: 0.5, bgcolor: slice.color }} />
                <Typography variant="body2" noWrap>
                  {slice.label}
                </Typography>
              </Stack>
              <Typography variant="body2" color="text.secondary" sx={{ whiteSpace: "nowrap" }}>
                {slice.value} · {pct}%
              </Typography>
            </Stack>
          );
        })}
      </Stack>
    </Stack>
  );
}