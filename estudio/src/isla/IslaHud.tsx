// Marcador fijo arriba (story.hud): quién es "el hijo" y cuánto le queda, o cuántas tareas van.
import React from "react";
import { useCurrentFrame, useVideoConfig } from "remotion";
import { useCaptionFont } from "../remotion/Captions";

export type Hud = { f0: number; f1: number; left: string; right?: string; c0?: number; c1?: number; n0?: number; n1?: number; total?: number };
const two = (n: number) => String(n).padStart(2, "0");

export const IslaHud: React.FC<{ hud?: Hud[] }> = ({ hud }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const ready = useCaptionFont();
  const h = hud?.find((x) => x.f0 <= frame && frame < x.f1);
  if (!ready || !h) return null;
  const k = height / 1920;
  const u = Math.min(1, (frame - h.f0) / Math.max(1, h.f1 - h.f0 - 1));
  let right = h.right ?? "";
  let low = false;
  if (h.c0 !== undefined && h.c1 !== undefined) {
    const s = Math.max(0, Math.round(h.c0 + (h.c1 - h.c0) * u));
    right = `${two(Math.floor(s / 3600))}:${two(Math.floor(s / 60) % 60)}:${two(s % 60)}`;
    low = s <= 600;
  }
  if (h.n0 !== undefined && h.n1 !== undefined) right = `${Math.round(h.n0 + (h.n1 - h.n0) * u)}${h.total ? "/" + h.total : ""}`;
  const pop = h.f0 === 0 ? 1 : Math.min(1, 0.9 + (frame - h.f0) * 0.025);
  return (
    <div style={{ position: "absolute", left: 0, width, top: height * 0.045, display: "flex", justifyContent: "center", transform: `scale(${pop})` }}>
      <div style={{
        display: "flex", alignItems: "center", gap: 26 * k, padding: `${12 * k}px ${16 * k}px ${12 * k}px ${30 * k}px`, borderRadius: 24 * k,
        background: "#14131c", border: `${5 * k}px solid #fff`, boxShadow: `0 ${8 * k}px ${20 * k}px rgba(0,0,0,.35)`,
        fontFamily: "CaptionFont, 'Segoe UI Emoji'", fontWeight: 700, fontSize: 52 * k, lineHeight: 1.1, color: "#fff", whiteSpace: "nowrap",
      }}>
        <span>{h.left}</span>
        <span style={{ background: low ? "#ff3b4e" : "#ffd84d", color: low ? "#fff" : "#14131c", borderRadius: 14 * k, padding: `${4 * k}px ${18 * k}px`, fontVariantNumeric: "tabular-nums" }}>{right}</span>
      </div>
    </div>
  );
};
