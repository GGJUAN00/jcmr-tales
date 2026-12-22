// Edición final de un video de Isla Guacamaya: frames de Blender + voces + efectos + música + subtítulos.
// npx remotion render src/index.ts Isla out/<proyecto>.mp4 --props=isla/projects/<proyecto>/timeline.json
import React from "react";
import { AbsoluteFill, Audio, Img, Sequence, interpolate, staticFile, useCurrentFrame } from "remotion";
import { type Caption } from "../remotion/Captions";
import { IslaCaptions, type Group } from "./IslaCaptions";
import { IslaBanners, type Banner } from "./IslaBanners";
import { IslaHud, type Hud } from "./IslaHud";
import { IslaFx, activeFx, fxImageStyle, type Fx } from "./IslaFx";

export type IslaClip = {
  src: string; from: number; volume?: number; durationInFrames?: number; loop?: boolean;
  trimBefore?: number; trimAfter?: number; fadeIn?: number; fadeOut?: number;
  duck?: [number, number][]; duckDb?: number; duckRamp?: number; // baja la música mientras alguien habla
};

// 1 donde no hay voz; 10^(duckDb/20) bajo cada tramo de voz, con rampas de duckRamp fotogramas.
const duckGain = (f: number, a: IslaClip): number => {
  if (!a.duck?.length) return 1;
  const low = Math.pow(10, (a.duckDb ?? -8) / 20);
  const r = a.duckRamp ?? 8;
  let k = 0;
  for (const [s, e] of a.duck) {
    if (f < s - r || f > e + r) continue;
    const w = f < s ? (f - (s - r)) / r : f > e ? (e + r - f) / r : 1;
    k = Math.max(k, w);
    if (k >= 1) break;
  }
  return 1 + (low - 1) * k;
};
export type IslaProps = {
  fps: number; width: number; height: number; durationInFrames: number;
  framesDir: string; ext: string; captions: Caption[]; groups: Group[]; audio: IslaClip[]; style?: "word" | "group" | "minimal" | "pro";
  banners?: Banner[];
  fx?: Fx[];
  hud?: Hud[];
};

const Clip: React.FC<{ a: IslaClip }> = ({ a }) => {
  const base = a.volume ?? 1;
  const len = a.durationInFrames;
  const vol = a.fadeIn || a.fadeOut || a.duck
    ? (f: number) => {
        const i = a.fadeIn ? interpolate(f, [0, a.fadeIn], [0, 1], { extrapolateRight: "clamp" }) : 1;
        const o = a.fadeOut && len ? interpolate(f, [len - a.fadeOut, len], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) : 1;
        return base * i * o * duckGain(f + a.from, a);
      }
    : base;
  return <Audio src={staticFile(a.src)} volume={vol} loop={a.loop} trimBefore={a.trimBefore} trimAfter={a.trimAfter} />;
};

export const Isla: React.FC<IslaProps> = ({ framesDir, ext, groups, audio, style, durationInFrames, banners, fx, hud }) => {
  const frame = useCurrentFrame();
  const n = Math.min(frame + 1, durationInFrames);
  const src = staticFile(`${framesDir}/${String(n).padStart(4, "0")}.${ext}`);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Img src={src} style={{ width: "100%", height: "100%", filter: "saturate(1.08) contrast(1.04)", ...fxImageStyle(activeFx(fx, frame), frame) }} />
      <IslaFx fx={fx} />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 62%, rgba(0,0,0,0.28) 100%)" }} />
      <IslaBanners banners={banners} />
      <IslaHud hud={hud} />
      <IslaCaptions groups={groups} word={style === "word"} minimal={style === "minimal"} pro={style === "pro"} />
      {audio.map((a, i) => (
        <Sequence key={i} from={a.from} durationInFrames={a.durationInFrames ?? (a.trimAfter !== undefined ? a.trimAfter - (a.trimBefore ?? 0) : undefined)} layout="none">
          <Clip a={a} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
