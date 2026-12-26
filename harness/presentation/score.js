function formatScore(value, digits = 3) {
  let shown = value.toFixed(digits);
  while (value < 1 && shown.startsWith('1.')) shown = value.toFixed(++digits);
  return shown;
}
