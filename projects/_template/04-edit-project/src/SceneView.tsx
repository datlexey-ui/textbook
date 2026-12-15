import React from "react";
import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import type { Scene } from "./storyboard";

export const SceneView: React.FC<{ scene: Scene }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const { fps, width } = useVideoConfig();
  const fadeIn = interpolate(frame, [0, 0.4 * fps], [0, 1], { extrapolateRight: "clamp" });
  const rise = interpolate(frame, [0, 0.4 * fps], [40, 0], { extrapolateRight: "clamp" });
  const unit = width / 1080;

  return (
    <AbsoluteFill
      style={{
        backgroundColor: "#0b0b0f",
        color: "#ffffff",
        fontFamily: "Inter, Helvetica, Arial, sans-serif",
        justifyContent: "center",
        alignItems: "center",
        padding: 80 * unit,
        opacity: fadeIn,
      }}
    >
      {scene.image ? (
        <Img src={staticFile(scene.image)} style={{ maxWidth: "80%", maxHeight: "45%", objectFit: "contain" }} />
      ) : null}
      <div style={{ fontSize: 96 * unit, fontWeight: 800, textAlign: "center", transform: `translateY(${rise}px)` }}>
        {scene.headline}
      </div>
      {scene.caption ? (
        <div style={{ fontSize: 52 * unit, marginTop: 32 * unit, color: "#ffd84d", textAlign: "center" }}>
          {scene.caption}
        </div>
      ) : null}
    </AbsoluteFill>
  );
};
