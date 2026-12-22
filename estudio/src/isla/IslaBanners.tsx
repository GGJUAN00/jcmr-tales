// Gancho visual en pantalla (retención): título grande en el primer segundo y tarjetas que cuentan la historia
// arriba (p. ej. "REGLA 1", "REGLA 1 ✕ ROTA"). Van en la franja superior segura de Shorts/TikTok (~11–26 %).
import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { useCaptionFont } from "../remotion/Captions";

export type Banner = { f0: number; f1: number; text: string; sub?: string; tone?: "title" | "rule" | "broken" | "info"; y?: number; scale?: number };

const TONES = {
  title: { bg: "#FFD84D", fg: "#1b1530", subBg: "#1b1530", subFg: "#FFFFFF" },
  rule: { bg: "#FFFFFF", fg: "#1b1530", subBg: "#7b5cd6", subFg: "#FFFFFF" },
  broken: { bg: "#FF4D5E", fg: "#FFFFFF", subBg: "#1b1530", subFg: "#FFFFFF" },
  info: { bg: "#1b1530", fg: "#FFFFFF", subBg: "#FFD84D", subFg: "#1b1530" },
};

const One: React.FC<{ b: Banner }> = ({ b }) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const k = height / 1920;
  const t = TONES[b.tone ?? "rule"];
  const age = frame - b.f0;
  const left = b.f1 - frame;
  // el título que abre el video ya está puesto en el fotograma 0 (es la portada)
  const pop = b.f0 === 0 ? 1 : spring({ frame: age, fps, config: { damping: 11, stiffness: 170, mass: 0.6 } });
  const out = interpolate(left, [0, 6], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const big = b.tone === "title";
  const sc = b.scale ?? 1;
  const size = (big ? 92 : 64) * k * sc;
  const wob = b.tone === "broken" ? Math.sin(age / 2.2) * 2.5 * Math.max(0, 1 - age / 18) : 0;
  return (
    <div style={{
      position: "absolute", left: 0, width, top: height * (b.y ?? (big ? 0.115 : 0.12)), display: "flex", flexDirection: "column", alignItems: "center",
      transform: `scale(${0.6 + 0.4 * pop}) rotate(${(big ? -2 : -1) + wob}deg)`, opacity: Math.min(pop * 1.4, 1) * out, transformOrigin: "50% 0%",
    }}>
      <div style={{
        background: t.bg, color: t.fg, fontFamily: "CaptionFont", fontWeight: 700, fontSize: size, lineHeight: 1.02,
        padding: `${16 * k}px ${34 * k}px ${12 * k}px`, borderRadius: 26 * k, maxWidth: width * (b.scale && b.scale < 1 ? 0.94 : 0.84), textAlign: "center",
        letterSpacing: 1.5 * k, boxShadow: `0 ${10 * k}px 0 rgba(0,0,0,0.28), 0 ${18 * k}px ${34 * k}px rgba(0,0,0,0.35)`,
        border: `${5 * k}px solid rgba(17,17,24,0.92)`,
      }}>{b.text}</div>
      {b.sub ? (
        <div style={{
          marginTop: 12 * k, background: t.subBg, color: t.subFg, fontFamily: "CaptionFont", fontWeight: 700, fontSize: (big ? 50 : 44) * k * sc,
          padding: `${8 * k}px ${24 * k}px`, borderRadius: 18 * k, maxWidth: width * 0.8, textAlign: "center",
          transform: `translateY(${(1 - pop) * 20 * k}px)`, boxShadow: `0 ${6 * k}px 0 rgba(0,0,0,0.25)`,
        }}>{b.sub}</div>
      ) : null}
    </div>
  );
};

export const IslaBanners: React.FC<{ banners?: Banner[] }> = ({ banners }) => {
  const frame = useCurrentFrame();
  const ready = useCaptionFont();
  if (!ready || !banners?.length) return null;
  const b = [...banners].reverse().find((x) => x.f0 <= frame && frame < x.f1);
  return b ? <One key={b.f0} b={b} /> : null;
};
