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

// A short status for a score that is not an ordinary ladder fit, shown
// wherever the number itself is shown (cards, tooltips, the model page), so
// a reader does not have to open the breakdown to learn it (Reed, 27 Dec 2026).
// Linked estimates (`linked_estimate`) are placed through newer benchmarks
// that are not rungs; other provisional scores are fixed-rung fits.
export function provisionalLabel(cap) {
  if (cap?.linked_estimate) return 'provisional estimate, linked through newer benchmarks, not measured on the ladder\'s rungs';
  if (cap?.provisional_note) return 'provisional';
  return '';
}
