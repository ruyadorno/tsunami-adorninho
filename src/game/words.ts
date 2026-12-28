/** Puts values into a text that has places for them: "LEVEL {n}" and { n: 4 } make "LEVEL 4". */
export function fill(template: string, values: Record<string, string | number>): string {
  return template.replace(/\{(\w+)\}/g, (whole, key: string) => (key in values ? String(values[key]) : whole));
}

/** 48200 as "48,200", or "48.200" where the language writes it so: the same on every device. */
export function points(score: number, thousands: string): string {
  return String(Math.max(0, Math.floor(score))).replace(/\B(?=(\d{3})+(?!\d))/g, thousands);
}
