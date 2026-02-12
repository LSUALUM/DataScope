// Muted color palette — avoids Recharts' default rainbow
export const COLORS = [
  '#6366f1', // indigo
  '#8b5cf6', // violet
  '#06b6d4', // cyan
  '#10b981', // emerald
  '#f59e0b', // amber
  '#ef4444', // red
  '#ec4899', // pink
  '#84cc16', // lime
];

export function getChartColor(index) {
  return COLORS[index % COLORS.length];
}
