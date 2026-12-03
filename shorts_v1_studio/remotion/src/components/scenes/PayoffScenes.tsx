import React from "react";
import { spring, useVideoConfig } from "remotion";
import {
  CheckCircle2,
  ShieldCheck,
  Terminal as TerminalIcon,
  Lock,
  BookOpen,
  ArrowUpRight,
  Sparkles,
} from "lucide-react";
import { COLORS, FONTS } from "../../theme";
import { EpisodeBeat } from "../../types";

interface SceneProps {
  beat: EpisodeBeat;
  localFrame: number;
  globalTimeSec: number;
}

export const UpgradeBannerScene: React.FC<SceneProps> = ({ localFrame }) => {
  const { fps } = useVideoConfig();
  const s1 = spring({ frame: localFrame, fps, config: { damping: 13, stiffness: 230 } });
  const s2 = spring({ frame: Math.max(0, localFrame - 14), fps, config: { damping: 14, stiffness: 220 } });
  const s3 = spring({ frame: Math.max(0, localFrame - 28), fps, config: { damping: 14, stiffness: 220 } });

  return (
    <div
      style={{
        width: "100%",
        height: "100%",
        display: "flex",
        flexDirection: "column",
        justifyContent: "center",
        padding: 48,
        gap: 28,
      }}
    >
      <div
        style={{
          display: "flex",
          alignItems: "center",
          gap: 16,
          transform: `scale(${0.9 + s1 * 0.1})`,
        }}
      >
        <ShieldCheck size={52} color={COLORS.emerald} />
        <div>
          <div style={{ fontFamily: FONTS.mono, fontSize: 20, fontWeight: 700, color: COLORS.emerald }}>
            CLOSING BOTH LEAKS
          </div>
          <div style={{ fontFamily: FONTS.sans, fontSize: 44, fontWeight: 900, color: COLORS.text }}>
            2 MODERN UPGRADES
          </div>
        </div>
      </div>

      {[
        {
          num: "01",
          title: "DNS over HTTPS (DoH)",
          sub: "RFC 8484 · Encrypts DNS queries inside Port 443",
          accent: COLORS.emerald,
          anim: s2,
        },
        {
          num: "02",
          title: "Encrypted Client Hello (ECH)",
          sub: "TLS 1.3 + RFC 9460 · Seals SNI via HPKE public key",
          accent: COLORS.violet,
          anim: s3,
        },
      ].map((step) => (
        <div
          key={step.num}
          style={{
            display: "flex",
            alignItems: "center",
            gap: 24,
            padding: "30px 30px",
            borderRadius: 26,
            backgroundColor: "rgba(15, 23, 42, 0.94)",
            border: `2.5px solid ${step.accent}`,
            boxShadow: `0 18px 48px ${step.accent}26`,
            transform: `translateX(${(1 - step.anim) * 50}px)`,
            opacity: step.anim,
          }}
        >
          <div
            style={{
              width: 74,
              height: 74,
              borderRadius: 20,
              backgroundColor: `${step.accent}24`,
              border: `2px solid ${step.accent}`,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              fontFamily: FONTS.mono,
              fontSize: 32,
              fontWeight: 900,
              color: step.accent,
              flexShrink: 0,
            }}
          >
            {step.num}
          </div>
          <div>
            <div style={{ fontFamily: FONTS.sans, fontSize: 32, fontWeight: 900, color: COLORS.text }}>
              {step.title}
            </div>
            <div style={{ fontFamily: FONTS.mono, fontSize: 19, color: COLORS.textMuted, marginTop: 6 }}>
              {step.sub}
            </div>
          </div>
        </div>
      ))}
    </div>
  );
};

export const EchEnvelopeDiffScene: React.FC<SceneProps> = ({ localFrame }) => {
  const { fps } = useVideoConfig();
  const s1 = spring({ frame: localFrame, fps, config: { damping: 14, stiffness: 200 } });
  const s2 = spring({ frame: Math.max(0, localFrame - 20), fps, config: { damping: 14, stiffness: 210 } });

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
      <div style={{ fontFamily: FONTS.mono, fontSize: 21, fontWeight: 700, color: COLORS.cyan, textAlign: "center" }}>
        WHAT YOUR ISP SEES ON THE WIRE · BEFORE vs. AFTER ECH
      </div>

      {/* BEFORE */}
      <div
        style={{
          padding: "28px 30px",
          borderRadius: 24,
          backgroundColor: "rgba(31, 12, 22, 0.85)",
          border: `2px solid ${COLORS.crimson}88`,
          opacity: s1 * 0.82,
          transform: `translateY(${(1 - s1) * 20}px)`,
        }}
      >
        <div style={{ fontFamily: FONTS.mono, fontSize: 18, fontWeight: 700, color: COLORS.crimson }}>
          ✕ STANDARD TLS 1.3 (NO ECH)
        </div>
        <div
          style={{
            fontFamily: FONTS.mono,
            fontSize: 30,
            fontWeight: 800,
            color: "#FDA4AF",
            textDecoration: "line-through",
            marginTop: 10,
          }}
        >
          SNI: bank-login.com
        </div>
      </div>

      {/* AFTER */}
      <div
        style={{
          padding: "32px 30px",
          borderRadius: 28,
          backgroundColor: "rgba(9, 24, 34, 0.96)",
          border: `3px solid ${COLORS.emerald}`,
          boxShadow: "0 22px 58px rgba(16, 185, 129, 0.25)",
          transform: `scale(${0.92 + s2 * 0.08})`,
          opacity: s2,
          display: "flex",
          flexDirection: "column",
          gap: 18,
        }}
      >
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <span style={{ fontFamily: FONTS.mono, fontSize: 20, fontWeight: 800, color: COLORS.emerald }}>
            ✓ TLS 1.3 + ECH ENABLED
          </span>
          <span style={{ fontFamily: FONTS.mono, fontSize: 17, color: COLORS.cyan }}>
            OUTER CLIENTHELLO
          </span>
        </div>

        <div
          style={{
            padding: "18px 22px",
            borderRadius: 16,
            backgroundColor: "rgba(56, 189, 248, 0.12)",
            border: "1.5px solid rgba(56, 189, 248, 0.45)",
          }}
        >
          <div style={{ fontFamily: FONTS.mono, fontSize: 16, color: COLORS.cyan, fontWeight: 700 }}>
            ISP ONLY SEES GENERIC CDN FRONT:
          </div>
          <div style={{ fontFamily: FONTS.mono, fontSize: 28, fontWeight: 800, color: COLORS.text, marginTop: 6 }}>
            outer_sni: cloudflare-ech.com
          </div>
        </div>

        <div
          style={{
            padding: "22px 24px",
            borderRadius: 18,
            backgroundColor: "rgba(16, 185, 129, 0.16)",
            border: `2px solid ${COLORS.emerald}`,
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
          }}
        >
          <div>
            <div style={{ fontFamily: FONTS.mono, fontSize: 16, color: "#6EE7B7", fontWeight: 700 }}>
              INNER CLIENTHELLO (HPKE SEALED)
            </div>
            <div style={{ fontFamily: FONTS.mono, fontSize: 25, fontWeight: 800, color: "#FFFFFF", marginTop: 6 }}>
              real_sni: ••••••••••••••
            </div>
          </div>
          <Lock size={40} color={COLORS.emerald} />
        </div>
      </div>
    </div>
  );
};

export const TerminalVerifyEchScene: React.FC<SceneProps> = ({ localFrame }) => {
  const { fps } = useVideoConfig();
  const cmd = "curl --ech hard https://crypto.cloudflare.com/cdn-cgi/trace";
  const charsShown = Math.min(cmd.length, Math.floor(localFrame * 1.15));
  const typedCmd = cmd.slice(0, charsShown);
  const showOutput = charsShown >= cmd.length;
  const outFrame = Math.max(0, localFrame - Math.ceil(cmd.length / 1.15));

  const outputLines = [
    { text: "fl=29f114", delay: 4, ok: false },
    { text: "h=crypto.cloudflare.com", delay: 12, ok: false },
    { text: "http=http/3", delay: 20, ok: false },
    { text: "tls=TLSv1.3", delay: 28, ok: true },
    { text: "sni=encrypted", delay: 38, ok: true },
  ];

  const badgeSpring = spring({
    frame: Math.max(0, outFrame - 42),
    fps,
    config: { damping: 13, stiffness: 250 },
  });

  return (
    <div
      style={{
        width: "100%",
        height: "100%",
        display: "flex",
        flexDirection: "column",
        justifyContent: "center",
        padding: 40,
        gap: 24,
      }}
    >
      <div
        style={{
          borderRadius: 24,
          overflow: "hidden",
          border: `2px solid ${COLORS.borderStrong}`,
          backgroundColor: "#060A13",
          boxShadow: "0 28px 65px rgba(0, 0, 0, 0.75)",
        }}
      >
        {/* Terminal Top Chrome */}
        <div
          style={{
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
            padding: "16px 24px",
            backgroundColor: "#111A2C",
            borderBottom: `1px solid ${COLORS.border}`,
          }}
        >
          <div style={{ display: "flex", gap: 10 }}>
            {["#F43F5E", "#F59E0B", "#10B981"].map((c) => (
              <span key={c} style={{ width: 13, height: 13, borderRadius: "50%", backgroundColor: c }} />
            ))}
          </div>
          <div style={{ display: "flex", alignItems: "center", gap: 8, color: COLORS.textMuted }}>
            <TerminalIcon size={18} />
            <span style={{ fontFamily: FONTS.mono, fontSize: 18 }}>zsh — ech-verify</span>
          </div>
          <span style={{ width: 46 }} />
        </div>

        {/* Terminal Body */}
        <div style={{ padding: "30px 28px", minHeight: 420, display: "flex", flexDirection: "column", gap: 14 }}>
          <div style={{ fontFamily: FONTS.mono, fontSize: 25, lineHeight: 1.5, color: COLORS.text, wordBreak: "break-word" }}>
            <span style={{ color: COLORS.emerald, fontWeight: 800 }}>❯ </span>
            <span style={{ color: COLORS.cyan }}>{typedCmd}</span>
            {!showOutput && (
              <span
                style={{
                  display: "inline-block",
                  width: 14,
                  height: 28,
                  backgroundColor: COLORS.cyan,
                  marginLeft: 4,
                  verticalAlign: "middle",
                  opacity: Math.floor(localFrame / 12) % 2 === 0 ? 1 : 0,
                }}
              />
            )}
          </div>

          {showOutput && (
            <div style={{ marginTop: 14, display: "flex", flexDirection: "column", gap: 10 }}>
              {outputLines.map((line) => {
                if (outFrame < line.delay) return null;
                return (
                  <div
                    key={line.text}
                    style={{
                      fontFamily: FONTS.mono,
                      fontSize: line.ok ? 29 : 23,
                      fontWeight: line.ok ? 800 : 500,
                      color: line.ok ? "#6EE7B7" : COLORS.textMuted,
                      backgroundColor: line.ok ? "rgba(16, 185, 129, 0.18)" : "transparent",
                      border: line.ok ? `1.5px solid ${COLORS.emerald}` : "none",
                      padding: line.ok ? "12px 18px" : "2px 6px",
                      borderRadius: 12,
                      display: "flex",
                      justifyContent: "space-between",
                      alignItems: "center",
                    }}
                  >
                    <span>{line.text}</span>
                    {line.ok && <CheckCircle2 size={26} color={COLORS.emerald} />}
                  </div>
                );
              })}
            </div>
          )}
        </div>
      </div>

      {badgeSpring > 0.05 && (
        <div
          style={{
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            gap: 12,
            padding: "16px 26px",
            borderRadius: 18,
            backgroundColor: "rgba(16, 185, 129, 0.16)",
            border: `2px solid ${COLORS.emerald}`,
            color: "#A7F3D0",
            fontFamily: FONTS.mono,
            fontSize: 22,
            fontWeight: 800,
            transform: `scale(${0.9 + badgeSpring * 0.1})`,
            opacity: badgeSpring,
          }}
        >
          <ShieldCheck size={28} color={COLORS.emerald} />
          VERIFIED: HOSTNAME SEALED END-TO-END
        </div>
      )}
    </div>
  );
};

export const CtaLoopCardScene: React.FC<SceneProps> = ({ localFrame }) => {
  const { fps } = useVideoConfig();
  const enter = spring({ frame: localFrame, fps, config: { damping: 14, stiffness: 200 } });

  return (
    <div
      style={{
        width: "100%",
        height: "100%",
        display: "flex",
        flexDirection: "column",
        justifyContent: "center",
        alignItems: "center",
        padding: 46,
        gap: 28,
        transform: `scale(${0.92 + enter * 0.08})`,
      }}
    >
      <div
        style={{
          width: "100%",
          padding: "38px 34px",
          borderRadius: 30,
          background: "linear-gradient(145deg, rgba(15,23,42,0.96) 0%, rgba(12,28,48,0.96) 100%)",
          border: `2.5px solid ${COLORS.cyan}`,
          boxShadow: "0 24px 64px rgba(56, 189, 248, 0.25)",
          display: "flex",
          flexDirection: "column",
          gap: 22,
        }}
      >
        <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
          <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
            <Sparkles size={28} color={COLORS.cyan} />
            <span style={{ fontFamily: FONTS.mono, fontSize: 20, fontWeight: 700, color: COLORS.cyan }}>
              COMPANION DEVELOPER LAB
            </span>
          </div>
          <ArrowUpRight size={30} color={COLORS.cyan} />
        </div>

        <div style={{ fontFamily: FONTS.sans, fontSize: 40, fontWeight: 900, color: COLORS.text, lineHeight: 1.15 }}>
          Wireshark Packet Lab &amp; TLS 1.3 / ECH Cheat Sheet
        </div>

        <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
          {[
            "Full .pcapng capture comparing HTTP, SNI & ECH",
            "Nginx / Cloudflare ECH deployment config",
            "Series Playlist: Novice → Intermediate → Architect",
          ].map((bullet) => (
            <div
              key={bullet}
              style={{
                display: "flex",
                alignItems: "center",
                gap: 12,
                fontFamily: FONTS.sans,
                fontSize: 23,
                color: "#CBD5E1",
                fontWeight: 600,
              }}
            >
              <CheckCircle2 size={24} color={COLORS.emerald} style={{ flexShrink: 0 }} />
              <span>{bullet}</span>
            </div>
          ))}
        </div>

        <div
          style={{
            marginTop: 8,
            padding: "18px 24px",
            borderRadius: 16,
            backgroundColor: "rgba(56, 189, 248, 0.16)",
            border: `1.5px solid ${COLORS.cyan}88`,
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
          }}
        >
          <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
            <BookOpen size={26} color={COLORS.cyan} />
            <span style={{ fontFamily: FONTS.mono, fontSize: 21, fontWeight: 800, color: COLORS.text }}>
              NETWORKING PLAYLIST · EP. 01
            </span>
          </div>
          <span style={{ fontFamily: FONTS.mono, fontSize: 19, color: COLORS.emerald, fontWeight: 800 }}>
            FREE REPO →
          </span>
        </div>
      </div>

      {/* Seamless Loop Visual Primer back into Beat 01 */}
      <div
        style={{
          fontFamily: FONTS.mono,
          fontSize: 22,
          fontWeight: 700,
          color: COLORS.textMuted,
          letterSpacing: "0.06em",
        }}
      >
        ↻ BECAUSE EVEN TODAY...
      </div>
    </div>
  );
};
