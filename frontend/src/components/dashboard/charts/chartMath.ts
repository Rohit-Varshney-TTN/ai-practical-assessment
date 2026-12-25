export function scaleLinear(
  value: number,
  domain: [number, number],
  range: [number, number],
): number {
  const [d0, d1] = domain;
  const [r0, r1] = range;
  if (d1 === d0) {
    return (r0 + r1) / 2;
  }
  return r0 + ((value - d0) / (d1 - d0)) * (r1 - r0);
}

export function maxOf(values: number[], floor = 1): number {
  const max = values.length > 0 ? Math.max(...values) : 0;
  return Math.max(max, floor);
}