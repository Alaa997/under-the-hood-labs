import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { Eye, Lock, ShieldAlert, Radio, Globe } from "lucide-react";
import { COLORS, FONTS } from "../../theme";
import { EpisodeBeat } from "../../types";

interface SceneProps {
  beat: EpisodeBeat;
  localFrame: number;
  globalTimeSec: number;
}

export const HookMythScene: React.FC<SceneProps> = ({ beat, localFrame, globalTimeSec }) => {
  const { fps } = useVideoConfig();

  // Trigger fracture synced within +-50ms of the spoken word "doesn't"
  const doesntWord = beat.words.find((w) => w.word.toLowerCase().includes("doesn"));
  const impactTime = doesntWord ? doesntWord.start : beat.start_sec + beat.speech_duration_sec * 0.72;
  const isImpacted = globalTimeSec >= impactTime - 0.04;
  const impactFrame = Math.max(0, Math.round((globalTimeSec - impactTime) * fps));

  const cardEnter = spring({
    frame: localFrame,
    fps,
    config: { damping: 14, stiffness: 200 },
  });

  const slam = isImpacted
    ? spring({
        frame: impactFrame,
        fps,
        config: { damping: 11, stiffness: 320, mass: 0.7 },
      })
    : 0;

  // Brief micro-shake on impact
  const shakeX =
    isImpacted && impactFrame < 14
      ? Math.sin(impactFrame * 2.9) * (14 - impactFrame) * 1.4
      : 0;

  return (
    <div
      style={{
        width: "100%",
        height: "100%",
        display: "flex",
        flexDirection: "column",
        justifyContent: "center",
        alignItems: "center",
        padding: 44,
        gap: 34,
        transform: `translateX(${shakeX}px)`,
      }}
    >
      {/* Top Dramatic Headline */}
      <div
        style={{
          fontFamily: FONTS.mono,
          fontSize: 22,
          fontWeight: 700,
          letterSpacing: "0.14em",
          color: isImpacted ? COLORS.crimson : COLORS.emerald,
          textTransform: "uppercase",
          padding: "8px 20px",
          borderRadius: 999,
          border: `1.5px solid ${isImpacted ? COLORS.crimson : COLORS.emerald}66`,
          backgroundColor: isImpacted ? "rgba(244,63,94,0.14)" : "rgba(16,185,129,0.12)",
          transform: `scale(${0.92 + cardEnter * 0.08})`,
        }}
      >
        {isImpacted ? "⚠ MYTH BUSTED · TRAFFIC INSPECTED" : "WHAT MOST DEVELOPERS BELIEVE"}
      </div>

      {/* Giant Browser Address Bar Card */}
      <div
        style={{
          width: "100%",
          borderRadius: 30,
          padding: "36px 34px",
          backgroundColor: "rgba(15, 23, 42, 0.94)",
          border: `2.5px solid ${isImpacted ? COLORS.crimson : COLORS.emerald}`,
          boxShadow: isImpacted
            ? "0 24px 60px rgba(244, 63, 94, 0.28)"
            : "0 24px 60px rgba(16, 185, 129, 0.22)",
          transform: `scale(${0.9 + cardEnter * 0.1}) rotate(${isImpacted ? -1.4 * slam : 0}deg)`,
          display: "flex",
          flexDirection: "column",
          gap: 26,
        }}
      >
        {/* Window dots */}
        <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
          <div style={{ display: "flex", gap: 10 }}>
            {["#F43F5E", "#F59E0B", "#10B981"].map((c) => (
              <span key={c} style={{ width: 14, height: 14, borderRadius: "50%", backgroundColor: c }} />
            ))}
          </div>
          <span style={{ fontFamily: FONTS.mono, fontSize: 18, color: COLORS.textMuted }}>
            TLS 1.3 · PORT 443
          </span>
        </div>

        {/* URL Omnibox */}
        <div
          style={{
            display: "flex",
            alignItems: "center",
            gap: 18,
            padding: "24px 26px",
            borderRadius: 20,
            backgroundColor: "#070B14",
            border: `2px solid ${isImpacted ? COLORS.crimson : COLORS.emerald}88`,
          }}
        >
          <div
            style={{
              width: 60,
              height: 60,
              borderRadius: 16,
              backgroundColor: isImpacted ? "rgba(244,63,94,0.18)" : "rgba(16,185,129,0.18)",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              flexShrink: 0,
            }}
          >
            {isImpacted ? (
              <ShieldAlert size={34} color={COLORS.crimson} strokeWidth={2.5} />
            ) : (
              <Lock size={34} color={COLORS.emerald} strokeWidth={2.5} />
            )}
          </div>
          <div style={{ fontFamily: FONTS.mono, fontSize: 36, fontWeight: 700, overflow: "hidden" }}>
            <span style={{ color: isImpacted ? COLORS.crimson : COLORS.emerald }}>https://</span>
            <span style={{ color: COLORS.text }}>bank-login.com</span>
          </div>
        </div>

        {/* Status Grid */}
        <div style={{ display: "flex", gap: 18 }}>
          <div
            style={{
              flex: 1,
              padding: "18px 20px",
              borderRadius: 16,
              backgroundColor: "rgba(16, 185, 129, 0.10)",
              border: "1px solid rgba(16, 185, 129, 0.35)",
            }}
          >
            <div style={{ fontFamily: FONTS.mono, fontSize: 16, color: COLORS.emerald, fontWeight: 700 }}>
              PAGE DATA
            </div>
            <div style={{ fontFamily: FONTS.sans, fontSize: 24, color: COLORS.text, fontWeight: 800, marginTop: 4 }}>
              Encrypted
            </div>
          </div>
          <div
            style={{
              flex: 1,
              padding: "18px 20px",
              borderRadius: 16,
              backgroundColor: isImpacted ? "rgba(244, 63, 94, 0.18)" : "rgba(148, 163, 184, 0.08)",
              border: `1.5px solid ${isImpacted ? COLORS.crimson : "rgba(148, 163, 184, 0.2)"}`,
            }}
          >
            <div
              style={{
                fontFamily: FONTS.mono,
                fontSize: 16,
                color: isImpacted ? COLORS.crimson : COLORS.textMuted,
                fontWeight: 700,
              }}
            >
              DOMAIN VISIBILITY
            </div>
            <div
              style={{
                fontFamily: FONTS.sans,
                fontSize: 24,
                color: isImpacted ? "#FFE4E6" : COLORS.textMuted,
                fontWeight: 800,
                marginTop: 4,
              }}
            >
              {isImpacted ? "EXPOSED TO ISP" : "Hidden... right?"}
            </div>
          </div>
        </div>
      </div>

      {/* Crimson Impact Stamp */}
      {isImpacted && (
        <div
          style={{
            padding: "18px 34px",
            borderRadius: 18,
            backgroundColor: COLORS.crimson,
            color: "#FFFFFF",
            fontFamily: FONTS.sans,
            fontSize: 38,
            fontWeight: 900,
            letterSpacing: "0.04em",
            boxShadow: "0 16px 45px rgba(244, 63, 94, 0.55)",
            transform: `scale(${interpolate(slam, [0, 1], [1.65, 1])}) rotate(-2deg)`,
            opacity: Math.min(1, slam * 2),
          }}
        >
          IT DOESN&apos;T HIDE THE SITE
        </div>
      )}
    </div>
  );
};

export const HookIspEyeScene: React.FC<SceneProps> = ({ localFrame }) => {
  const { fps } = useVideoConfig();
  const enter = spring({ frame: localFrame, fps, config: { damping: 15, stiffness: 210 } });
  const scanPos = ((localFrame * 5.5) % 100);

  const logs = [
    { ts: "17:42:01.104", domain: "bank-login.com", proto: "DNS + SNI", delay: 4 },
    { ts: "17:42:02.418", domain: "health-portal.org", proto: "TLS SNI", delay: 16 },
    { ts: "17:42:03.892", domain: "private-docs.dev", proto: "DNS + SNI", delay: 28 },
    { ts: "17:42:05.011", domain: "salary-negotiation.io", proto: "TLS SNI", delay: 40 },
  ];

  return (
    <div
      style={{
        width: "100%",
        height: "100%",
        display: "flex",
        flexDirection: "column",
        justifyContent: "center",
        padding: 44,
        gap: 26,
      }}
    >
      {/* ISP NOC Header */}
      <div
        style={{
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          padding: "22px 26px",
          borderRadius: 22,
          backgroundColor: "rgba(31, 14, 24, 0.94)",
          border: `2px solid ${COLORS.crimson}`,
          transform: `translateY(${(1 - enter) * -24}px)`,
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 16 }}>
          <div
            style={{
              width: 58,
              height: 58,
              borderRadius: 16,
              backgroundColor: "rgba(244, 63, 94, 0.2)",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
            }}
          >
            <Eye size={34} color={COLORS.crimson} />
          </div>
          <div>
            <div style={{ fontFamily: FONTS.sans, fontSize: 30, fontWeight: 900, color: COLORS.text }}>
              ISP WIRE MONITOR
            </div>
            <div style={{ fontFamily: FONTS.mono, fontSize: 18, color: "#FDA4AF" }}>
              SUBSCRIBER 192.168.1.4 · LIVE STREAM
            </div>
          </div>
        </div>
        <div style={{ display: "flex", alignItems: "center", gap: 8, color: COLORS.crimson }}>
          <Radio size={24} />
          <span style={{ fontFamily: FONTS.mono, fontSize: 18, fontWeight: 700 }}>REC</span>
        </div>
      </div>

      {/* Live Captured Domain Table */}
      <div
        style={{
          position: "relative",
          borderRadius: 26,
          padding: 28,
          backgroundColor: "rgba(11, 18, 32, 0.94)",
          border: `1.5px solid ${COLORS.borderStrong}`,
          overflow: "hidden",
          display: "flex",
          flexDirection: "column",
          gap: 16,
        }}
      >
        {/* Animated Radar Sweep Bar */}
        <div
          style={{
            position: "absolute",
            left: 0,
            right: 0,
            top: `${scanPos}%`,
            height: 3,
            background: `linear-gradient(90deg, transparent, ${COLORS.crimson}, transparent)`,
            boxShadow: `0 0 18px ${COLORS.crimson}`,
            opacity: 0.75,
          }}
        />

        {logs.map((row, i) => {
          const rowSpring = spring({
            frame: Math.max(0, localFrame - row.delay),
            fps,
            config: { damping: 14, stiffness: 240 },
          });
          return (
            <div
              key={row.domain}
              style={{
                display: "flex",
                alignItems: "center",
                justifyContent: "space-between",
                padding: "20px 22px",
                borderRadius: 16,
                backgroundColor: i === 0 ? "rgba(244, 63, 94, 0.16)" : "rgba(15, 23, 42, 0.85)",
                border: `1.5px solid ${i === 0 ? COLORS.crimson : COLORS.border}`,
                transform: `translateX(${(1 - rowSpring) * 45}px)`,
                opacity: rowSpring,
              }}
            >
              <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
                <Globe size={24} color={i === 0 ? COLORS.crimson : COLORS.cyan} />
                <div>
                  <div style={{ fontFamily: FONTS.mono, fontSize: 25, fontWeight: 700, color: COLORS.text }}>
                    {row.domain}
                  </div>
                  <div style={{ fontFamily: FONTS.mono, fontSize: 16, color: COLORS.textMuted }}>
                    {row.ts} · TCP :443
                  </div>
                </div>
              </div>
              <span
                style={{
                  fontFamily: FONTS.mono,
                  fontSize: 16,
                  fontWeight: 700,
                  padding: "7px 14px",
                  borderRadius: 10,
                  backgroundColor: "rgba(244, 63, 94, 0.22)",
                  color: "#FDA4AF",
                  border: "1px solid rgba(244, 63, 94, 0.45)",
                }}
              >
                {row.proto}
              </span>
            </div>
          );
        })}
      </div>
    </div>
  );
};
