import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig } from "remotion";

// "Editing works" check: text + moving circle. Used by tools/scripts/smoke-test.sh.
export const SmokeTest: React.FC = () => {
  const frame = useCurrentFrame();
  const { width, durationInFrames } = useVideoConfig();
  const x = interpolate(frame, [0, durationInFrames], [-200, 200]);
  return (
    <AbsoluteFill style={{ backgroundColor: "#111", justifyContent: "center", alignItems: "center" }}>
      <div style={{ color: "#fff", fontSize: width / 12, fontWeight: 800, fontFamily: "Helvetica, Arial" }}>
        Editing works
      </div>
      <div
        style={{
          marginTop: 60,
          width: 120,
          height: 120,
          borderRadius: 60,
          background: "#d7f75b",
          transform: `translateX(${x}px)`,
        }}
      />
    </AbsoluteFill>
  );
};
