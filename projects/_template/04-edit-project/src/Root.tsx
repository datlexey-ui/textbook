import React from "react";
import { Composition, Sequence } from "remotion";
import { FPS, SIZE } from "./format";
import { Main } from "./Main";
import { SmokeTest } from "./SmokeTest";
import { TEST_FRAGMENT, totalSeconds } from "./storyboard";

const TestFragment: React.FC = () => (
  <Sequence from={-Math.round(TEST_FRAGMENT.from * FPS)}>
    <Main />
  </Sequence>
);

export const RemotionRoot: React.FC = () => (
  <>
    <Composition
      id="Main"
      component={Main}
      durationInFrames={Math.round(totalSeconds() * FPS)}
      fps={FPS}
      width={SIZE.width}
      height={SIZE.height}
    />
    <Composition
      id="TestFragment"
      component={TestFragment}
      durationInFrames={Math.round(TEST_FRAGMENT.duration * FPS)}
      fps={FPS}
      width={SIZE.width}
      height={SIZE.height}
    />
    <Composition id="SmokeTest" component={SmokeTest} durationInFrames={2 * FPS} fps={FPS} width={SIZE.width} height={SIZE.height} />
  </>
);
