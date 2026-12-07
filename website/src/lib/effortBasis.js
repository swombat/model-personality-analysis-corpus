// The effort row a capability score was read from, in words.
// Scores from the full pipeline use the median of a model's published effort
// rows. Provisional entries are read from one Artificial Analysis row chosen
// by an explicit rule (the only row, the provider default, the capture's
// effort) and say which in `effort_basis`. A provisional entry without one
// must not fall back to the median wording: MiniMax M4 and Qwen4 35B A3B did,
// while scored from AA's max and xhigh rows (Mira's 7 Dec 2026 review).
export function effortBasis(cap, medianWording = 'median thinking budget') {
  if (cap?.effort_basis) return cap.effort_basis;
  if (cap?.provisional_note) return `AA's ${cap.point_variant || 'default'} row (see the provisional note)`;
  return medianWording;
}
