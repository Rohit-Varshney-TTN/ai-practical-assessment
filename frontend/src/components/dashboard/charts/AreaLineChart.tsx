import Box from "@mui/material/Box";
import Typography from "@mui/material/Typography";
import { useMemo } from "react";

import { CHART_ACCENT } from "@/constants/dashboard";
import { maxOf, scaleLinear } from "@/components/dashboard/charts/chartMath";

type Series = {
  key: string;
  label: string;
  color: string;
  values: number[];
};

type AreaLineChartProps = {
  labels: string[];
  series: Series[];
  height?: number;
  emptyMessage?: string;
};

const PADDING = { top: 12, right: 12, bottom: 28, left: 36 };

export function AreaLineChart({
  labels,
  series,
  height = 240,
  emptyMessage = "No data for this period",
}: AreaLineChartProps) {
  const width = 640;
  const innerW = width - PADDING.left - PADDING.right;
  const innerH = height - PADDING.top - PADDING.bottom;

  const { maxY, paths, areaPaths } = useMemo(() => {
    const allValues = series.flatMap((item) => item.values);
    const ymax = maxOf(allValues, 1);
    const xStep = labels.length > 1 ? innerW / (labels.length - 1) : 0;

    const built = series.map((item) => {
      const points = item.values.map((value, index) => {
        const x = PADDING.left + (labels.length > 1 ? index * xStep : innerW / 2);
        const y = PADDING.top + scaleLinear(value, [0, ymax], [innerH, 0]);
        return { x, y };
      });
      const line = points.map((point, index) => `${index === 0 ? "M" : "L"}${point.x},${point.y}`).join(" ");
      const area =
        points.length > 0
          ? `${line} L${points[points.length - 1]?.x ?? PADDING.left},${PADDING.top + innerH} L${points[0]?.x ?? PADDING.left},${PADDING.top + innerH} Z`
          : "";
      return { line, area };
    });

    return { maxY: ymax, paths: built.map((item) => item.line), areaPaths: built.map((item) => item.area) };
  }, [innerH, innerW, labels.length, series]);

  const hasData = series.some((item) => item.values.some((value) => value > 0));

  if (!hasData) {
    return (
      <Box
        sx={{
          height,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          color: "text.secondary",
        }}
      >
        <Typography variant="body2">{emptyMessage}</Typography>
      </Box>
    );
  }

  return (
    <Box sx={{ width: "100%", overflowX: "auto" }}>
      <Box sx={{ minWidth: 320, position: "relative" }}>
        <svg
          viewBox={`0 0 ${width} ${height}`}
          width="100%"
          height={height}
          role="img"
          aria-label="Tickets created versus resolved over time"
        >
          {[0, 0.25, 0.5, 0.75, 1].map((tick) => {
            const y = PADDING.top + innerH * tick;
            const value = Math.round(maxY * (1 - tick));
            return (
              <g key={tick}>
                <line
                  x1={PADDING.left}
                  y1={y}
                  x2={width - PADDING.right}
                  y2={y}
                  stroke={CHART_ACCENT.grid}
                  strokeWidth={1}
                />
                <text x={4} y={y + 4} fill="currentColor" fontSize="10" opacity={0.7}>
                  {value}
                </text>
              </g>
            );
          })}

          {series.map((item, seriesIndex) => (
            <path
              key={`${item.key}-area`}
              d={areaPaths[seriesIndex]}
              fill={item.color}
              opacity={0.18}
            />
          ))}
          {series.map((item, seriesIndex) => (
            <path
              key={item.key}
              d={paths[seriesIndex]}
              fill="none"
              stroke={item.color}
              strokeWidth={2.5}
              strokeLinejoin="round"
              strokeLinecap="round"
            />
          ))}
        </svg>

        <Box
          sx={{
            display: "flex",
            justifyContent: "space-between",
            px: 1,
            mt: -2,
            color: "text.secondary",
          }}
        >
          {labels.map((label) => (
            <Typography key={label} variant="caption" sx={{ fontSize: "0.65rem" }}>
              {label}
            </Typography>
          ))}
        </Box>

        <Box sx={{ display: "flex", gap: 2, mt: 1, px: 1 }}>
          {series.map((item) => (
            <Box key={item.key} sx={{ display: "flex", alignItems: "center", gap: 0.75 }}>
              <Box sx={{ width: 10, height: 10, borderRadius: "50%", bgcolor: item.color }} />
              <Typography variant="caption">{item.label}</Typography>
            </Box>
          ))}
        </Box>
      </Box>
    </Box>
  );
}