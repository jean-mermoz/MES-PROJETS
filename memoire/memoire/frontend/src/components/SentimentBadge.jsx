import { ThumbsUp, ThumbsDown, Minus } from "lucide-react";
import { sentimentCfg } from "../theme";

function SentimentIcon({ sentiment, size = 12 }) {
  const l = (sentiment || "").toLowerCase();
  if (l.includes("positif") || l.includes("positive")) return <ThumbsUp size={size} strokeWidth={2.5} />;
  if (l.includes("negatif") || l.includes("négatif") || l.includes("negative")) return <ThumbsDown size={size} strokeWidth={2.5} />;
  return <Minus size={size} strokeWidth={2.5} />;
}

export default function SentimentBadge({ sentiment, confiance }) {
  const c = sentimentCfg(sentiment);
  return (
    <span className="sentiment-badge" style={{ background: c.bg, border: `1px solid ${c.border}`, color: c.color, display: "inline-flex", alignItems: "center", gap: 5 }}>
      <SentimentIcon sentiment={sentiment} size={11} />
      {sentiment}
      {confiance != null && <span style={{ fontSize: 10, fontWeight: 500, opacity: .75 }}>· {confiance?.toFixed(1)}%</span>}
    </span>
  );
}
