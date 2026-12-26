import React from 'react';
import { AbsoluteFill, Img, staticFile } from 'remotion';

export type DouyinCoverProps = {
  badgeText: string;
  topRightTag?: string;
  titleLine1: string;
  titleLine2: string;
  subtitle: string;
  heroAsset: string;
  muscleOverlayAsset?: string;
  bgGhostWord?: string;
  titleLine1Size?: number;
  titleLine2Size?: number;
};

const EMBER_PARTICLES = [
  { x: 24, y: 54, r: 2.6, o: 0.78 },
  { x: 29, y: 47, r: 1.8, o: 0.65 },
  { x: 34, y: 61, r: 3.1, o: 0.85 },
  { x: 38, y: 42, r: 2.0, o: 0.58 },
  { x: 43, y: 56, r: 2.4, o: 0.88 },
  { x: 47, y: 36, r: 1.7, o: 0.62 },
  { x: 52, y: 49, r: 2.9, o: 0.92 },
  { x: 56, y: 39, r: 1.9, o: 0.7 },
  { x: 60, y: 58, r: 2.5, o: 0.84 },
  { x: 65, y: 45, r: 2.2, o: 0.74 },
  { x: 69, y: 53, r: 3.0, o: 0.8 },
  { x: 74, y: 41, r: 1.8, o: 0.62 },
  { x: 78, y: 59, r: 2.3, o: 0.72 },
  { x: 21, y: 38, r: 1.6, o: 0.45 },
  { x: 81, y: 35, r: 1.8, o: 0.52 },
  { x: 31, y: 29, r: 1.5, o: 0.48 },
  { x: 68, y: 27, r: 1.7, o: 0.55 },
  { x: 45, y: 23, r: 1.9, o: 0.62 },
  { x: 55, y: 21, r: 2.1, o: 0.68 },
  { x: 39, y: 65, r: 2.6, o: 0.76 },
  { x: 61, y: 64, r: 2.4, o: 0.78 },
  { x: 50, y: 62, r: 3.2, o: 0.9 },
  { x: 16, y: 49, r: 1.5, o: 0.4 },
  { x: 85, y: 48, r: 1.7, o: 0.46 },
];

/**
 * 3:4 竖版抖音黑金科技 HUD 系列爆款封面（1200x1600）
 * - 严格保留左右 >= 8% 安全区、最底 14% (224px) 纯暗场无文字防遮挡
 * - 呼应系列黑白写实日漫主角 + 炽热琥珀橙红核心能量 + 顶光束与暗金 HUD 刻度环
 */
export const DouyinCoverScene: React.FC<DouyinCoverProps> = ({
  badgeText,
  topRightTag = 'ZERO REST · 4 MOVES',
  titleLine1,
  titleLine2,
  subtitle,
  heroAsset,
  muscleOverlayAsset,
  bgGhostWord = 'SUPERSET',
  titleLine1Size = 146,
  titleLine2Size = 184,
}) => {
  return (
    <AbsoluteFill
      style={{
        backgroundColor: '#040302',
        overflow: 'hidden',
        fontFamily: '"Microsoft YaHei", "PingFang SC", "Noto Sans SC", sans-serif',
      }}
    >
      {/* 1. 深邃黑金底场渐变 */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          background:
            'radial-gradient(ellipse 72% 48% at 50% 28%, rgba(168, 92, 18, 0.24) 0%, rgba(42, 22, 6, 0.14) 48%, rgba(4, 3, 2, 1) 100%)',
        }}
      />

      {/* 2. 背景超大极淡描边英文 */}
      <div
        style={{
          position: 'absolute',
          top: 295,
          left: 0,
          width: '100%',
          textAlign: 'center',
          fontSize: 210,
          fontWeight: 900,
          fontFamily: 'Impact, "Arial Black", sans-serif',
          letterSpacing: 16,
          color: 'transparent',
          WebkitTextStroke: '2px rgba(245, 184, 46, 0.08)',
          userSelect: 'none',
        }}
      >
        {bgGhostWord}
      </div>

      {/* 3. 顶部丁达尔暖金体积光束 + 双层精密暗金 HUD 圆环 + 十字星芒 */}
      <svg
        width={1200}
        height={1600}
        viewBox="0 0 1200 1600"
        style={{ position: 'absolute', inset: 0, pointerEvents: 'none' }}
      >
        <defs>
          <linearGradient id="coverRayMain" x1="50%" y1="0%" x2="50%" y2="100%">
            <stop offset="0%" stopColor="#FFE699" stopOpacity="0.46" />
            <stop offset="38%" stopColor="#F5A623" stopOpacity="0.18" />
            <stop offset="100%" stopColor="#F5A623" stopOpacity="0" />
          </linearGradient>
          <linearGradient id="coverRayShaft" x1="50%" y1="0%" x2="50%" y2="100%">
            <stop offset="0%" stopColor="#FFF5CC" stopOpacity="0.52" />
            <stop offset="55%" stopColor="#F5B82E" stopOpacity="0.12" />
            <stop offset="100%" stopColor="#F5B82E" stopOpacity="0" />
          </linearGradient>
          <radialGradient id="starFlare" cx="50%" cy="50%" r="50%">
            <stop offset="0%" stopColor="#FFF9DF" stopOpacity="1" />
            <stop offset="30%" stopColor="#FFD147" stopOpacity="0.7" />
            <stop offset="100%" stopColor="#FF7A18" stopOpacity="0" />
          </radialGradient>
          <filter id="coverBlur28">
            <feGaussianBlur stdDeviation="28" />
          </filter>
          <filter id="coverBlur14">
            <feGaussianBlur stdDeviation="14" />
          </filter>
        </defs>

        {/* 丁达尔顶光主锥 */}
        <polygon points="390,0 810,0 1090,940 110,940" fill="url(#coverRayMain)" filter="url(#coverBlur28)" />
        <polygon points="480,0 565,0 440,860 250,860" fill="url(#coverRayShaft)" filter="url(#coverBlur14)" />
        <polygon points="585,0 655,0 740,880 610,880" fill="url(#coverRayShaft)" filter="url(#coverBlur14)" />
        <polygon points="695,0 755,0 960,820 820,820" fill="url(#coverRayShaft)" filter="url(#coverBlur14)" />

        {/* 背后双层暗金 HUD 科技刻度环 */}
        <g transform="translate(600, 505)">
          <circle r={425} fill="none" stroke="rgba(245, 166, 35, 0.3)" strokeWidth={2} />
          <circle
            r={425}
            fill="none"
            stroke="rgba(255, 212, 96, 0.78)"
            strokeWidth={3.5}
            strokeDasharray="135 280 95 400"
            transform="rotate(-38)"
          />
          <circle
            r={388}
            fill="none"
            stroke="rgba(245, 166, 35, 0.16)"
            strokeWidth={1.5}
            strokeDasharray="4 10"
          />
          <circle r={345} fill="none" stroke="rgba(245, 166, 35, 0.22)" strokeWidth={1.2} />

          {/* 水平准星延长线 */}
          <line x1={-520} y1={-40} x2={-340} y2={-40} stroke="rgba(255, 200, 80, 0.32)" strokeWidth={1.4} />
          <line x1={340} y1={-40} x2={520} y2={-40} stroke="rgba(255, 200, 80, 0.32)" strokeWidth={1.4} />

          {/* 左侧十字星芒 */}
          <g transform="translate(-423, -40)">
            <circle r={24} fill="url(#starFlare)" opacity={0.85} />
            <line x1={-56} y1={0} x2={56} y2={0} stroke="#FFE79E" strokeWidth={2} opacity={0.85} />
            <line x1={0} y1={-42} x2={0} y2={42} stroke="#FFE79E" strokeWidth={2} opacity={0.85} />
            <circle r={4.5} fill="#FFFFFF" />
          </g>

          {/* 右侧十字星芒 */}
          <g transform="translate(423, -40)">
            <circle r={24} fill="url(#starFlare)" opacity={0.85} />
            <line x1={-56} y1={0} x2={56} y2={0} stroke="#FFE79E" strokeWidth={2} opacity={0.85} />
            <line x1={0} y1={-42} x2={0} y2={42} stroke="#FFE79E" strokeWidth={2} opacity={0.85} />
            <circle r={4.5} fill="#FFFFFF" />
          </g>
        </g>
      </svg>

      {/* 4. 主角硬核黑白日漫立绘（四周与底部柔和羽化融入纯黑底，同时额外对原图左肩黑块边缘做平滑过渡） */}
      <div
        style={{
          position: 'absolute',
          left: '50%',
          top: 40,
          width: 1020,
          height: 1180,
          transform: 'translateX(-50%)',
          WebkitMaskImage:
            'radial-gradient(ellipse 52% 54% at 50% 45%, rgba(0,0,0,1) 50%, rgba(0,0,0,0.85) 72%, rgba(0,0,0,0) 100%)',
          maskImage:
            'radial-gradient(ellipse 52% 54% at 50% 45%, rgba(0,0,0,1) 50%, rgba(0,0,0,0.85) 72%, rgba(0,0,0,0) 100%)',
          mixBlendMode: 'lighten',
        }}
      >
        <Img
          src={staticFile(heroAsset)}
          style={{
            width: '100%',
            height: '100%',
            objectFit: 'contain',
            filter: 'contrast(1.36) brightness(1.06)',
          }}
        />
        {/* 温和遮盖原图左肩局部黑块裁切边 */}
        <div
          style={{
            position: 'absolute',
            left: '3%',
            top: '38%',
            width: '14%',
            height: '18%',
            background: 'radial-gradient(ellipse at center, rgba(4,3,2,1) 38%, rgba(4,3,2,0) 100%)',
            pointerEvents: 'none',
          }}
        />
      </div>

      {/* 5. 原生腹肌炽热熔岩能量着色（精准落在主角真正腹肌区 y=755~1020，胸肌保持纯黑白高对比） */}
      {muscleOverlayAsset && (
        <>
          <div
            style={{
              position: 'absolute',
              left: '50%',
              top: 760,
              width: 340,
              height: 300,
              transform: 'translateX(-50%)',
              background:
                'radial-gradient(ellipse 46% 48% at 50% 48%, rgba(255, 200, 72, 1) 0%, rgba(255, 108, 12, 0.96) 52%, rgba(205, 32, 0, 0.65) 80%, rgba(205, 32, 0, 0) 100%)',
              mixBlendMode: 'color',
              pointerEvents: 'none',
            }}
          />
          <div
            style={{
              position: 'absolute',
              left: '50%',
              top: 765,
              width: 310,
              height: 280,
              transform: 'translateX(-50%)',
              background:
                'radial-gradient(ellipse 44% 46% at 50% 48%, rgba(255, 188, 56, 0.56) 0%, rgba(255, 92, 10, 0.42) 55%, rgba(205, 32, 0, 0) 100%)',
              mixBlendMode: 'hard-light',
              pointerEvents: 'none',
            }}
          />
        </>
      )}

      {/* 5.5 腹肌中心炽热熔岩能量光核 + 十字爆发星芒（y=865 对齐脐上腹直肌中心） */}
      <div
        style={{
          position: 'absolute',
          left: '50%',
          top: 865,
          width: 340,
          height: 250,
          transform: 'translate(-50%, -50%)',
          borderRadius: '50%',
          background:
            'radial-gradient(ellipse at center, rgba(255, 224, 115, 0.58) 0%, rgba(255, 112, 16, 0.46) 40%, rgba(215, 48, 0, 0.18) 70%, rgba(215, 48, 0, 0) 100%)',
          filter: 'blur(22px)',
          mixBlendMode: 'screen',
          pointerEvents: 'none',
        }}
      />
      <svg
        width={1200}
        height={1600}
        viewBox="0 0 1200 1600"
        style={{ position: 'absolute', inset: 0, pointerEvents: 'none' }}
      >
        {/* 腹肌核心交叉白金星芒 */}
        <g transform="translate(596, 860)">
          <circle r={34} fill="url(#starFlare)" opacity={0.92} />
          <line x1={-76} y1={0} x2={76} y2={0} stroke="#FFF4C2" strokeWidth={2.6} opacity={0.9} />
          <line x1={0} y1={-54} x2={0} y2={54} stroke="#FFF4C2" strokeWidth={2.6} opacity={0.9} />
          <circle r={6} fill="#FFFFFF" />
        </g>

        {/* 浮游炽热火星金尘粒子 */}
        {EMBER_PARTICLES.map((p, idx) => (
          <g key={idx}>
            <circle
              cx={(p.x / 100) * 1200}
              cy={(p.y / 100) * 1600}
              r={p.r * 2.4}
              fill="rgba(255, 145, 24, 0.34)"
            />
            <circle
              cx={(p.x / 100) * 1200}
              cy={(p.y / 100) * 1600}
              r={p.r}
              fill="#FFE494"
              opacity={p.o}
            />
          </g>
        ))}
      </svg>

      {/* 6. 底部深黑渐变衬底（确保主标题绝对锐利 + 最底 14% 纯净黑场） */}
      <div
        style={{
          position: 'absolute',
          left: 0,
          bottom: 0,
          width: '100%',
          height: 690,
          background:
            'linear-gradient(180deg, rgba(4,3,2,0) 0%, rgba(4,3,2,0.58) 28%, rgba(4,3,2,0.94) 56%, rgba(4,3,2,1) 78%, rgba(4,3,2,1) 100%)',
          pointerEvents: 'none',
        }}
      />

      {/* 7. 左上角系列斜切橙红科技徽章 + 3 条斜切短杠 */}
      <div
        style={{
          position: 'absolute',
          top: 66,
          left: 88,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'flex-end',
          gap: 7,
        }}
      >
        <div
          style={{
            padding: '10px 26px',
            border: '2.5px solid #FF6A00',
            background: 'linear-gradient(135deg, rgba(255, 106, 0, 0.22) 0%, rgba(20, 9, 3, 0.84) 100%)',
            boxShadow: '0 0 24px rgba(255, 106, 0, 0.42), inset 0 0 12px rgba(255, 140, 30, 0.22)',
            transform: 'skewX(-12deg)',
            borderRadius: 4,
          }}
        >
          <span
            style={{
              display: 'inline-block',
              transform: 'skewX(6deg)',
              color: '#FFFFFF',
              fontSize: 28,
              fontWeight: 900,
              letterSpacing: 2.2,
              fontFamily: 'Impact, "Arial Black", sans-serif',
              textShadow: '0 0 12px rgba(255, 200, 120, 0.5)',
            }}
          >
            {badgeText}
          </span>
        </div>
        <div style={{ display: 'flex', gap: 7, marginRight: 10 }}>
          {[0, 1, 2].map((i) => (
            <div
              key={i}
              style={{
                width: 22,
                height: 6,
                backgroundColor: '#FF7A18',
                transform: 'skewX(-28deg)',
                boxShadow: '0 0 10px rgba(255, 122, 24, 0.8)',
              }}
            />
          ))}
        </div>
      </div>

      {/* 右上角极简科技微标（左右视觉平衡） */}
      <div
        style={{
          position: 'absolute',
          top: 76,
          right: 92,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'flex-end',
          gap: 6,
        }}
      >
        <span
          style={{
            fontSize: 18,
            fontWeight: 700,
            letterSpacing: 3,
            color: 'rgba(255, 214, 130, 0.72)',
            fontFamily: 'Consolas, monospace',
          }}
        >
          {topRightTag}
        </span>
        <div
          style={{
            width: 110,
            height: 2,
            background: 'linear-gradient(90deg, rgba(245,184,46,0) 0%, #F5B82E 100%)',
          }}
        />
      </div>

      {/* 8. 中下部爆款超大中文主标题 + 副标（位于安全区：底部留足 242px > 14% 纯暗场） */}
      <div
        style={{
          position: 'absolute',
          left: 96,
          right: 96,
          bottom: 242,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          textAlign: 'center',
        }}
      >
        {/* 主标题第一行：纯白超大发光粗体 */}
        <div
          style={{
            fontSize: titleLine1Size,
            fontWeight: 900,
            color: '#FFFFFF',
            lineHeight: 1.05,
            letterSpacing: 12,
            textShadow:
              '0 10px 34px rgba(0,0,0,0.96), 0 0 28px rgba(255, 255, 255, 0.36), 0 4px 10px rgba(0,0,0,0.9)',
            whiteSpace: 'nowrap',
          }}
        >
          {titleLine1}
        </div>

        {/* 主标题第二行：白金 -> 亮琥珀 -> 炽热橙红渐变超大粗体 */}
        <div
          style={{
            marginTop: 6,
            fontSize: titleLine2Size,
            fontWeight: 900,
            lineHeight: 1.06,
            letterSpacing: 14,
            background: 'linear-gradient(180deg, #FFF6D6 0%, #FFD054 34%, #FF8418 72%, #FF5500 100%)',
            WebkitBackgroundClip: 'text',
            WebkitTextFillColor: 'transparent',
            filter:
              'drop-shadow(0 10px 26px rgba(0, 0, 0, 0.96)) drop-shadow(0 0 28px rgba(255, 118, 16, 0.58))',
            whiteSpace: 'nowrap',
          }}
        >
          {titleLine2}
        </div>

        {/* 极细暖金光条 */}
        <div
          style={{
            marginTop: 22,
            width: 560,
            height: 2.5,
            background:
              'linear-gradient(90deg, rgba(255,150,30,0) 0%, rgba(255,212,96,0.92) 50%, rgba(255,150,30,0) 100%)',
            boxShadow: '0 0 14px rgba(255, 180, 40, 0.6)',
          }}
        />

        {/* 利落卖点副标题 */}
        <div
          style={{
            marginTop: 22,
            fontSize: 44,
            fontWeight: 800,
            color: 'rgba(255, 250, 240, 0.96)',
            letterSpacing: 5,
            textShadow: '0 4px 18px rgba(0, 0, 0, 0.96)',
            whiteSpace: 'nowrap',
          }}
        >
          {subtitle}
        </div>
      </div>
    </AbsoluteFill>
  );
};
