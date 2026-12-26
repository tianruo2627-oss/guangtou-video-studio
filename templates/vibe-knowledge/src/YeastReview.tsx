import React from 'react';
import { Series } from 'remotion';
import { Background, Stage, Watermark } from './components/Chrome';
import { DUR } from './data';
import { S1Hook } from './scenes/S1Hook';
import { S2Chapter } from './scenes/S2Chapter';
import { S3Amino } from './scenes/S3Amino';
import { S4Total } from './scenes/S4Total';
import { S5Label } from './scenes/S5Label';
import { S6Verdict } from './scenes/S6Verdict';

/**
 * Vibe 知识大赏默认示范模板（纯字幕静音版）
 * 如需加自备授权 BGM：将音频放至 public/bgm.mp3，按需引入 <Audio src={staticFile('bgm.mp3')} /> 即可。
 */
export const YeastReview: React.FC = () => (
  <Stage>
    <Background />
    <Series>
      <Series.Sequence durationInFrames={DUR.hook}>
        <S1Hook />
      </Series.Sequence>
      <Series.Sequence durationInFrames={DUR.chapter}>
        <S2Chapter dur={DUR.chapter} />
      </Series.Sequence>
      <Series.Sequence durationInFrames={DUR.amino}>
        <S3Amino />
      </Series.Sequence>
      <Series.Sequence durationInFrames={DUR.total}>
        <S4Total />
      </Series.Sequence>
      <Series.Sequence durationInFrames={DUR.label}>
        <S5Label />
      </Series.Sequence>
      <Series.Sequence durationInFrames={DUR.verdict}>
        <S6Verdict />
      </Series.Sequence>
    </Series>
    <Watermark />
  </Stage>
);
