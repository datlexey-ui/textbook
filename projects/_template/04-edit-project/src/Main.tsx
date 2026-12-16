import React from "react";
import { AbsoluteFill, Audio, Sequence, staticFile, useVideoConfig } from "remotion";
import { MUSIC, SCENES, VOICEOVER } from "./storyboard";
import { SceneView } from "./SceneView";

export const Main: React.FC = () => {
  const { fps } = useVideoConfig();
  return (
    <AbsoluteFill style={{ backgroundColor: "#0b0b0f" }}>
      {SCENES.map((s) => (
        <Sequence key={s.id} from={Math.round(s.start * fps)} durationInFrames={Math.round(s.duration * fps)}>
          <SceneView scene={s} />
        </Sequence>
      ))}
      {VOICEOVER ? <Audio src={staticFile(VOICEOVER)} /> : null}
      {MUSIC ? <Audio src={staticFile(MUSIC)} volume={0.15} /> : null}
    </AbsoluteFill>
  );
};
