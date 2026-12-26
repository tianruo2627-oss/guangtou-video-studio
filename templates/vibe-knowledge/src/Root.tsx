import React from 'react';
import { Composition } from 'remotion';
import { YeastReview } from './YeastReview';
import { FPS, OUT_H, OUT_W } from './theme';
import { TOTAL } from './data';

export const RemotionRoot: React.FC = () => (
  <>
    {/* 默认示范模板：Vibe 知识大赏 4:3 纯字幕科普（新建期数可复制 src/scenes 与 src/data 独立建目录） */}
    <Composition
      id="YeastReview"
      component={YeastReview}
      durationInFrames={TOTAL}
      fps={FPS}
      width={OUT_W}
      height={OUT_H}
    />
  </>
);
