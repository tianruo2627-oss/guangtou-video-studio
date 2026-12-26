import React from 'react';
import { Composition } from 'remotion';
import { demoConfig } from './data/demoConfig';
import { highKneesAction, highKneesConfig } from './data/highKneesConfig';
import { ActionScene } from './scenes/ActionScene';
import { FullVideo } from './scenes/FullVideo';
import { IntroScene } from './scenes/IntroScene';

export const RemotionRoot: React.FC = () => {
  const { fps, width, height, intro, actions } = demoConfig;

  const introFrames = Math.round(intro.durationInSeconds * fps);
  const firstAction = actions[0];
  const firstActionFrames = Math.round(firstAction.durationInSeconds * fps);
  const totalFrames =
    introFrames +
    actions.reduce((sum, item) => sum + Math.round(item.durationInSeconds * fps), 0);

  return (
    <>
      {/* 完整成片示范：片头 + 动作段 */}
      <Composition
        id="FullVideo"
        component={FullVideo}
        durationInFrames={totalFrames}
        fps={fps}
        width={width}
        height={height}
        defaultProps={{ config: demoConfig }}
      />

      {/* 单独预览/渲染：片头目录段 */}
      <Composition
        id="IntroScene"
        component={IntroScene}
        durationInFrames={introFrames}
        fps={fps}
        width={width}
        height={height}
        defaultProps={{ config: demoConfig }}
      />

      {/* 单独预览/渲染：程序化动作骨架示范 */}
      <Composition
        id="ActionScene"
        component={ActionScene}
        durationInFrames={firstActionFrames}
        fps={fps}
        width={width}
        height={height}
        defaultProps={{ config: demoConfig, action: firstAction }}
      />

      {/* 实拍视频叠加示范：原地高抬腿 4 秒黑金 HUD 单段成片 */}
      <Composition
        id="HighKneesAction"
        component={ActionScene}
        durationInFrames={Math.round(highKneesAction.durationInSeconds * fps)}
        fps={fps}
        width={width}
        height={height}
        defaultProps={{ config: highKneesConfig, action: highKneesAction }}
      />
    </>
  );
};
