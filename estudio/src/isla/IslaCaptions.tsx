// Subtítulos de Isla / JCMR Tales.
//  - "minimal" (predeterminado desde el episodio 2): frases cortas, letra limpia y pequeña, fondo translúcido suave,
//    entrada tranquila con fundido y palabras clave en dorado suave.
//  - "word" / "group": el estilo grande con borde negro y entrada "pop" (Don Bruma y el piloto).
// Zona segura de Shorts/TikTok: lejos de la franja inferior (~20 %) y del borde derecho.
import React from "react";
import { interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { useCaptionFont } from "../remotion/Captions";

export type Part = { t: string; yellow?: boolean };
export type Group = { t: string; f: number; end: number; sfx?: boolean; y?: number; yellow?: boolean; parts?: Part[] };

const Minimal: React.FC<{ g: Group; frame: number }> = ({ g, frame }) => {
  const { width, height } = useVideoConfig();
  const k = height / 1920;
  const age = frame - g.f;
  const left = g.end - frame;
  const opacity = Math.min(
    interpolate(age, [0, 5], [0, 1], { extrapolateRight: "clamp" }),
    interpolate(left, [0, 4], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }),
  );
  const rise = interpolate(age, [0, 6], [10 * k, 0], { extrapolateRight: "clamp" });
  const size = 54 * k;
  const parts = g.parts ?? [{ t: g.t, yellow: g.yellow }];
  return (
    <div style={{
      position: "absolute", left: 0, width, top: height * (g.y ?? 0.735), display: "flex", justifyContent: "center",
      opacity, transform: `translateY(${rise}px)`,
    }}>
      <div style={{
        maxWidth: width * 0.78, padding: `${12 * k}px ${26 * k}px`, borderRadius: 22 * k,
        background: "rgba(12, 14, 20, 0.42)", textAlign: "center",
        fontFamily: "'Segoe UI', 'Segoe UI Variable Display', system-ui, sans-serif", fontWeight: 600, fontSize: size,
        lineHeight: 1.25, letterSpacing: 0.3 * k, color: "#F7F7F5", textShadow: `0 ${2 * k}px ${10 * k}px rgba(0,0,0,0.45)`,
      }}>
        {parts.map((p, i) => (
          <span key={i} style={p.yellow ? { color: "#FFE08A" } : undefined}>{(i ? " " : "") + p.t}</span>
        ))}
      </div>
    </div>
  );
};

// "pro" (predeterminado): palabra por palabra como Don Bruma, pero pulido — un poco más pequeño, borde fino,
// sombra suave en capas, entrada corta y elegante y palabras clave en amarillo cálido.
const Pro: React.FC<{ g: Group; frame: number }> = ({ g, frame }) => {
  const { width, height } = useVideoConfig();
  const k = height / 1920;
  const age = frame - g.f;
  const scale = interpolate(age, [0, 3, 6], [0.86, 1.04, 1], { extrapolateRight: "clamp" });
  const lift = interpolate(age, [0, 5], [14 * k, 0], { extrapolateRight: "clamp" });
  const opacity = interpolate(age, [0, 2], [0, 1], { extrapolateRight: "clamp" });
  const size = (g.sfx ? 132 : 100) * k;
  const color = g.sfx || g.yellow ? "#FFD84D" : "#FFFFFF";
  return (
    <div style={{
      position: "absolute", left: width * 0.06, width: width * 0.8, top: height * (g.y ?? 0.64) - size * 0.6, textAlign: "center",
      fontFamily: "CaptionFont", fontWeight: 700, fontSize: size, lineHeight: 1.08, color, letterSpacing: 1.5 * k,
      WebkitTextStroke: `${9 * k}px rgba(17, 17, 24, 0.92)`, paintOrder: "stroke fill",
      textShadow: [`0 ${3 * k}px 0 rgba(0,0,0,0.35)`, `0 ${10 * k}px ${22 * k}px rgba(0,0,0,0.45)`].join(", "),
      opacity, transform: `translateY(${lift}px) scale(${scale}) rotate(${g.sfx ? -3 : 0}deg)`, transformOrigin: "50% 60%",
    }}>{g.t}</div>
  );
};

export const IslaCaptions: React.FC<{ groups: Group[]; word?: boolean; minimal?: boolean; pro?: boolean }> = ({ groups, word, minimal, pro }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const ready = useCaptionFont();
  const g = [...groups].reverse().find((x) => x.f <= frame && frame < x.end);
  if (!g) return null;
  if (minimal) return <Minimal g={g} frame={frame} />;
  if (!ready) return null;
  if (pro) return <Pro g={g} frame={frame} />;
  const k = height / 1920;
  const age = frame - g.f;
  const scale = interpolate(age, [0, 3, 6], [0.7, 1.1, 1], { extrapolateRight: "clamp" });
  const size = (g.sfx ? 150 : word ? 118 : 96) * k;
  const color = g.sfx || g.yellow ? "#FFE14D" : "#FFFFFF";
  const style: React.CSSProperties = {
    position: "absolute", left: width * 0.05, width: width * 0.82, top: height * (g.y ?? 0.62) - size * 0.6, textAlign: "center",
    fontFamily: "CaptionFont", fontWeight: 700, fontSize: size, lineHeight: 1.1, color,
    WebkitTextStroke: `${16 * k}px #111`, paintOrder: "stroke fill",
    textShadow: `0 ${7 * k}px ${12 * k}px rgba(0,0,0,0.5)`, transform: `scale(${scale}) rotate(${g.sfx ? -4 : 0}deg)`, transformOrigin: "50% 60%",
  };
  return <div style={style}>{g.t}</div>;
};
