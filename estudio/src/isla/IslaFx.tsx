// Efectos de pantalla por tramos (story.fx). "rewind": imagen de cinta rebobinando — tinte frío, líneas de barrido,
// temblor horizontal y la marca ⏪ arriba a la izquierda.
import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";

export type Fx = { f0: number; f1: number; type: "rewind" };

export const activeFx = (fx: Fx[] | undefined, frame: number) => (fx ?? []).find((x) => frame >= x.f0 && frame < x.f1);

// filtro y desplazamiento que se aplican a la imagen del fotograma mientras dura el efecto
export const fxImageStyle = (fx: Fx | undefined, frame: number): React.CSSProperties => {
  if (!fx) return {};
  const j = Math.sin(frame * 2.7) * 7 + Math.sin(frame * 7.3) * 4;
  return { transform: `translateX(${j.toFixed(1)}px)`, filter: "saturate(0.75) hue-rotate(-12deg) contrast(1.18) brightness(1.05)" };
};

export const IslaFx: React.FC<{ fx?: Fx[] }> = ({ fx }) => {
  const frame = useCurrentFrame();
  const a = activeFx(fx, frame);
  if (!a) return null;
  const blink = Math.floor(frame / 6) % 2 === 0;
  const band = ((frame * 37) % 1920) - 120;
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <AbsoluteFill style={{ background: "rgba(40,120,255,0.12)", mixBlendMode: "screen" }} />
      <AbsoluteFill style={{ background: "repeating-linear-gradient(0deg, rgba(0,0,0,0.13) 0px, rgba(0,0,0,0.13) 2px, rgba(0,0,0,0) 2px, rgba(0,0,0,0) 6px)" }} />
      <div style={{ position: "absolute", left: 0, right: 0, top: band, height: 90, background: "linear-gradient(180deg, rgba(255,255,255,0), rgba(255,255,255,0.16), rgba(255,255,255,0))" }} />
      <div style={{ position: "absolute", left: 56, top: 300, fontFamily: "CaptionFont", fontWeight: 700, fontSize: 64, color: "#ffffff",
                    textShadow: "0 0 18px rgba(79,209,255,0.95), 0 4px 0 rgba(0,0,0,0.5)", opacity: blink ? 1 : 0.35 }}>⏪ REBOBINANDO</div>
    </AbsoluteFill>
  );
};
