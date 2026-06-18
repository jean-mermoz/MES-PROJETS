export const CI = {
  orange:  "#E8720A",
  orange2: "#F89B30",
  green:   "#009A44",
  green2:  "#00C958",
  red:     "#C00000",
  white:   "#FFFFFF",
  dark:    "#1A0D00",
  bg:      "#F5EFE4",
  card:    "#FDF8F0",
  border:  "#E8C99A",
  text:    "#2C1A06",
  muted:   "#9A7050",
};

export const sentimentColor = (s) => {
  if (!s) return CI.muted;
  const l = s.toLowerCase();
  if (l.includes("positif") || l.includes("positive")) return CI.green;
  if (l.includes("negatif") || l.includes("négatif") || l.includes("negative")) return CI.red;
  return CI.orange;
};

export const sentimentEmoji = (s) => {
  if (!s) return "😐";
  const l = s.toLowerCase();
  if (l.includes("positif") || l.includes("positive")) return "😊";
  if (l.includes("negatif") || l.includes("négatif") || l.includes("negative")) return "😠";
  return "😐";
};

export const sentimentCfg = (s) => {
  const l = (s || "").toLowerCase();
  if (l.includes("positif") || l.includes("positive"))
    return { bg: "#D6F5E3", color: "#1A6635", border: "#8FDAAC", emoji: "😊" };
  if (l.includes("negatif") || l.includes("négatif") || l.includes("negative"))
    return { bg: "#FDEAEA", color: "#8B1A1A", border: "#F5AAAA", emoji: "😠" };
  return   { bg: "#FEF3DE", color: "#7A4800", border: "#F5CC80", emoji: "😐" };
};
