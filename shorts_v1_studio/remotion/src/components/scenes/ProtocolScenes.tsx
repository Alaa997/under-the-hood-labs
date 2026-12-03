import React from "react";
import { spring, useVideoConfig } from "remotion";
import { CheckCircle2, Lock, Server, ShieldAlert, AlertTriangle, Search } from "lucide-react";
import { COLORS, FONTS } from "../../theme";
import { EpisodeBeat } from "../../types";

interface SceneProps {
  beat: EpisodeBeat;
  localFrame: number;
  globalTimeSec: number;
}

export const PacketDiffEncryptedScene: React.FC<SceneProps> = ({ localFrame }) => {
  const { fps } = useVideoConfig();
  const rows = [
    { label: "URL PATH", plain: "POST /api/v1/transfer", cipher: "0x8f3c 91a2 4d0e b721", delay: 5 },
    { label: "AUTH TOKEN", plain: "Bearer eyJhbGciOi...", cipher: "0x4a19 e07c f21b 88d0", delay: 22 },
    { label: "JSON BODY", plain: '{"to":"acct_99","amt":4500}', cipher: "0xd62e 51fa 90c4 13ae", delay: 40 },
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
        gap: 24,
      }}
    >
      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
        <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
          <Lock size={34} color={COLORS.emerald} />
          <span style={{ fontFamily: FONTS.sans, fontSize: 34, fontWeight: 900, color: COLORS.text }}>
            WHAT HTTPS PROTECTS
          </span>
        </div>
        <span
          style={{
            fontFamily: FONTS.mono,
            fontSize: 18,
            fontWeight: 700,
            color: COLORS.emerald,
            padding: "8px 16px",
            borderRadius: 12,
            backgroundColor: "rgba(16,185,129,0.16)",
            border: "1px solid rgba(16,185,129,0.45)",
          }}
        >
          AEAD · SEALED
        </span>
      </div>

      {rows.map((r) => {
        const enter = spring({
          frame: Math.max(0, localFrame - r.delay),
          fps,
          config: { damping: 14, stiffness: 220 },
        });
        const encryptedPhase = localFrame > r.delay + 26;
        return (
          <div
            key={r.label}
            style={{
              padding: "24px 26px",
              borderRadius: 22,
              backgroundColor: encryptedPhase ? "rgba(10, 31, 26, 0.94)" : "rgba(15, 23, 42, 0.92)",
              border: `2px solid ${encryptedPhase ? COLORS.emerald : COLORS.borderStrong}`,
              transform: `translateY(${(1 - enter) * 28}px)`,
              opacity: enter,
              display: "flex",
              flexDirection: "column",
              gap: 12,
            }}
          >
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <span style={{ fontFamily: FONTS.mono, fontSize: 18, fontWeight: 700, color: COLORS.cyan }}>
                {r.label}
              </span>
              <span
                style={{
                  display: "inline-flex",
                  alignItems: "center",
                  gap: 6,
                  fontFamily: FONTS.mono,
                  fontSize: 16,
                  fontWeight: 700,
                  color: COLORS.emerald,
                }}
              >
                <CheckCircle2 size={18} />
                HIDDEN FROM ISP
              </span>
            </div>
            <div
              style={{
                fontFamily: FONTS.mono,
                fontSize: 22,
                color: COLORS.textMuted,
                textDecoration: encryptedPhase ? "line-through" : "none",
                opacity: encryptedPhase ? 0.45 : 0.95,
              }}
            >
              {r.plain}
            </div>
            <div
              style={{
                fontFamily: FONTS.mono,
                fontSize: 26,
                fontWeight: 700,
                color: "#6EE7B7",
                backgroundColor: "rgba(16, 185, 129, 0.12)",
                padding: "12px 16px",
                borderRadius: 12,
                letterSpacing: "0.04em",
              }}
            >
              {r.cipher}
            </div>
          </div>
        );
      })}
    </div>
  );
};

export const TwistSplitScene: React.FC<SceneProps> = ({ localFrame }) => {
  const { fps } = useVideoConfig();
  const s1 = spring({ frame: localFrame, fps, config: { damping: 14, stiffness: 220 } });
  const s2 = spring({ frame: Math.max(0, localFrame - 16), fps, config: { damping: 12, stiffness: 260 } });

  return (
    <div
      style={{
        width: "100%",
        height: "100%",
        display: "flex",
        flexDirection: "column",
        justifyContent: "center",
        padding: 46,
        gap: 28,
      }}
    >
      {/* Top Safe Half */}
      <div
        style={{
          padding: "36px 32px",
          borderRadius: 28,
          backgroundColor: "rgba(10, 31, 26, 0.92)",
          border: `2px solid ${COLORS.emerald}`,
          transform: `scale(${0.92 + s1 * 0.08})`,
          display: "flex",
          alignItems: "center",
          gap: 24,
        }}
      >
        <Lock size={54} color={COLORS.emerald} />
        <div>
          <div style={{ fontFamily: FONTS.mono, fontSize: 19, color: COLORS.emerald, fontWeight: 700 }}>
            HTTP PAYLOAD & HEADERS
          </div>
          <div style={{ fontFamily: FONTS.sans, fontSize: 40, fontWeight: 900, color: COLORS.text }}>
            100% ENCRYPTED
          </div>
        </div>
      </div>

      {/* VS Divider */}
      <div style={{ display: "flex", alignItems: "center", gap: 18 }}>
        <div style={{ flex: 1, height: 2, backgroundColor: `${COLORS.crimson}66` }} />
        <span
          style={{
            fontFamily: FONTS.mono,
            fontSize: 22,
            fontWeight: 900,
            color: COLORS.crimson,
            padding: "8px 20px",
            borderRadius: 999,
            backgroundColor: "rgba(244,63,94,0.18)",
            border: `1.5px solid ${COLORS.crimson}`,
          }}
        >
          YET STILL EXPOSED
        </span>
        <div style={{ flex: 1, height: 2, backgroundColor: `${COLORS.crimson}66` }} />
      </div>

      {/* Bottom Leak Half */}
      <div
        style={{
          padding: "40px 32px",
          borderRadius: 28,
          backgroundColor: "rgba(38, 12, 23, 0.95)",
          border: `3px solid ${COLORS.crimson}`,
          boxShadow: "0 20px 60px rgba(244, 63, 94, 0.32)",
          transform: `scale(${0.88 + s2 * 0.12})`,
          opacity: s2,
          display: "flex",
          flexDirection: "column",
          gap: 18,
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 18 }}>
          <AlertTriangle size={50} color={COLORS.crimson} />
          <div>
            <div style={{ fontFamily: FONTS.mono, fontSize: 20, color: "#FDA4AF", fontWeight: 700 }}>
              TARGET DOMAIN NAME
            </div>
            <div style={{ fontFamily: FONTS.sans, fontSize: 42, fontWeight: 900, color: "#FFFFFF" }}>
              2 CLEARTEXT LEAKS
            </div>
          </div>
        </div>
        <div style={{ display: "flex", gap: 16, marginTop: 8 }}>
          {["1. Plaintext DNS (:53)", "2. TLS ClientHello SNI"].map((item) => (
            <div
              key={item}
              style={{
                flex: 1,
                fontFamily: FONTS.mono,
                fontSize: 20,
                fontWeight: 700,
                color: "#FFE4E6",
                backgroundColor: "rgba(244, 63, 94, 0.22)",
                border: "1px solid rgba(244, 63, 94, 0.55)",
                padding: "16px 18px",
                borderRadius: 16,
                textAlign: "center",
              }}
            >
              {item}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export const WiresharkSniScene: React.FC<SceneProps> = ({ beat, localFrame, globalTimeSec }) => {
  const { fps } = useVideoConfig();
  const enter = spring({ frame: localFrame, fps, config: { damping: 15, stiffness: 210 } });

  // Pulse crimson highlight when "SNI" or "ASCII" is spoken
  const asciiWord = beat.words.find((w) => w.word.toLowerCase().includes("ascii"));
  const highlightOn = !asciiWord || globalTimeSec >= beat.start_sec + 0.6;
  const pulse = 0.72 + 0.28 * Math.sin(localFrame * 0.22);

  return (
    <div
      style={{
        width: "100%",
        height: "100%",
        display: "flex",
        flexDirection: "column",
        justifyContent: "center",
        padding: 40,
        gap: 22,
        transform: `scale(${0.94 + enter * 0.06})`,
      }}
    >
      {/* Authentic Wireshark Dissector Window */}
      <div
        style={{
          borderRadius: 24,
          overflow: "hidden",
          border: `2px solid ${COLORS.borderStrong}`,
          backgroundColor: "#0A101D",
          boxShadow: "0 24px 60px rgba(0,0,0,0.65)",
        }}
      >
        {/* Title bar */}
        <div
          style={{
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
            padding: "16px 24px",
            backgroundColor: "#121C30",
            borderBottom: `1px solid ${COLORS.border}`,
          }}
        >
          <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
            <Search size={22} color={COLORS.cyan} />
            <span style={{ fontFamily: FONTS.mono, fontSize: 20, fontWeight: 700, color: COLORS.text }}>
              Wireshark · tls.handshake.extensions_server_name
            </span>
          </div>
          <span style={{ fontFamily: FONTS.mono, fontSize: 17, color: COLORS.crimson, fontWeight: 700 }}>
            RFC 6066
          </span>
        </div>

        {/* Protocol Tree Pane */}
        <div style={{ padding: "22px 26px", display: "flex", flexDirection: "column", gap: 10 }}>
          {[
            { indent: 0, text: "▼ Transport Layer Security (Record Layer: Handshake)", col: COLORS.textMuted },
            { indent: 22, text: "▼ Handshake Protocol: Client Hello (Type 1)", col: COLORS.cyan },
            { indent: 44, text: "▼ Extension: server_name (0x0000, len=19)", col: COLORS.amber },
          ].map((line) => (
            <div
              key={line.text}
              style={{
                paddingLeft: line.indent,
                fontFamily: FONTS.mono,
                fontSize: 21,
                fontWeight: 600,
                color: line.col,
              }}
            >
              {line.text}
            </div>
          ))}

          {/* Highlighted SNI Field */}
          <div
            style={{
              marginLeft: 56,
              marginTop: 6,
              padding: "14px 20px",
              borderRadius: 14,
              backgroundColor: "rgba(244, 63, 94, 0.22)",
              border: `2px solid ${COLORS.crimson}`,
              boxShadow: highlightOn ? `0 0 26px rgba(244, 63, 94, ${0.45 * pulse})` : "none",
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
            }}
          >
            <span style={{ fontFamily: FONTS.mono, fontSize: 23, fontWeight: 800, color: "#FFFFFF" }}>
              Server Name: bank-login.com
            </span>
            <span
              style={{
                fontFamily: FONTS.mono,
                fontSize: 16,
                fontWeight: 800,
                color: COLORS.crimson,
                backgroundColor: "#070B14",
                padding: "5px 12px",
                borderRadius: 8,
              }}
            >
              PLAIN ASCII
            </span>
          </div>
        </div>

        {/* Raw Hex + ASCII Wire Dump */}
        <div
          style={{
            borderTop: `1px solid ${COLORS.border}`,
            backgroundColor: "#060A13",
            padding: "22px 26px",
            fontFamily: FONTS.mono,
            fontSize: 20,
            lineHeight: 1.7,
            color: COLORS.textMuted,
          }}
        >
          <div style={{ color: COLORS.cyan, fontSize: 16, fontWeight: 700, marginBottom: 8 }}>
            RAW WIRE BYTES (HEX → ASCII)
          </div>
          <div style={{ display: "flex", justifyContent: "space-between" }}>
            <span>0090  16 03 01 02 00 01 00 01  fc 03 03 9a 4f 1c</span>
            <span style={{ color: "#64748B" }}>..........O.</span>
          </div>
          <div style={{ display: "flex", justifyContent: "space-between" }}>
            <span>
              00a0  00 00 00 13 00 11 00 00  0e{" "}
              <span style={{ color: COLORS.crimson, fontWeight: 800, backgroundColor: "rgba(244,63,94,0.22)", padding: "1px 4px", borderRadius: 4 }}>
                62 61 6e 6b 2d
              </span>
            </span>
            <span style={{ color: COLORS.crimson, fontWeight: 800 }}>.....bank-</span>
          </div>
          <div style={{ display: "flex", justifyContent: "space-between" }}>
            <span>
              00b0  {" "}
              <span style={{ color: COLORS.crimson, fontWeight: 800, backgroundColor: "rgba(244,63,94,0.22)", padding: "1px 4px", borderRadius: 4 }}>
                6c 6f 67 69 6e 2e 63 6f  6d
              </span>{" "}
              00 17 00 00 ff
            </span>
            <span style={{ color: COLORS.crimson, fontWeight: 800 }}>login.com...</span>
          </div>
        </div>
      </div>

      <div
        style={{
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          gap: 12,
          fontFamily: FONTS.mono,
          fontSize: 21,
          fontWeight: 700,
          color: "#FDA4AF",
        }}
      >
        <ShieldAlert size={24} color={COLORS.crimson} />
        ZERO DECRYPTION NEEDED — READ DIRECTLY OFF TCP :443
      </div>
    </div>
  );
};

export const CdnMultitenantScene: React.FC<SceneProps> = ({ localFrame }) => {
  const { fps } = useVideoConfig();
  const topEnter = spring({ frame: localFrame, fps, config: { damping: 14, stiffness: 200 } });
  const hosts = [
    { name: "shop-api.net", cert: "X.509 Cert #104", active: false, delay: 14 },
    { name: "bank-login.com", cert: "X.509 Cert #289", active: true, delay: 24 },
    { name: "dev-docs.io", cert: "X.509 Cert #412", active: false, delay: 34 },
    { name: "stream-app.tv", cert: "X.509 Cert #907", active: false, delay: 44 },
  ];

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
        gap: 28,
      }}
    >
      <div style={{ fontFamily: FONTS.mono, fontSize: 20, fontWeight: 700, color: COLORS.cyan, letterSpacing: "0.08em" }}>
        WHY SNI EXISTS · MULTI-TENANT CLOUD HOSTING
      </div>

      {/* Shared Edge IP Card */}
      <div
        style={{
          width: "84%",
          padding: "26px 30px",
          borderRadius: 24,
          backgroundColor: "rgba(15, 23, 42, 0.96)",
          border: `2.5px solid ${COLORS.cyan}`,
          boxShadow: "0 18px 46px rgba(56, 189, 248, 0.22)",
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          transform: `scale(${0.9 + topEnter * 0.1})`,
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 18 }}>
          <Server size={42} color={COLORS.cyan} />
          <div>
            <div style={{ fontFamily: FONTS.sans, fontSize: 30, fontWeight: 900, color: COLORS.text }}>
              SHARED CLOUD CDN IP
            </div>
            <div style={{ fontFamily: FONTS.mono, fontSize: 22, color: COLORS.cyan, fontWeight: 700 }}>
              104.18.32.7 : 443
            </div>
          </div>
        </div>
        <span
          style={{
            fontFamily: FONTS.mono,
            fontSize: 17,
            fontWeight: 700,
            color: COLORS.amber,
            padding: "8px 14px",
            borderRadius: 10,
            backgroundColor: "rgba(245,158,11,0.16)",
            border: "1px solid rgba(245,158,11,0.45)",
          }}
        >
          10,000+ SITES
        </span>
      </div>

      {/* Question Connector */}
      <div
        style={{
          fontFamily: FONTS.mono,
          fontSize: 20,
          fontWeight: 700,
          color: COLORS.amber,
          padding: "10px 22px",
          borderRadius: 999,
          backgroundColor: "rgba(245, 158, 11, 0.14)",
          border: "1.5px solid rgba(245, 158, 11, 0.45)",
        }}
      >
        ↓ &quot;WHICH TLS CERTIFICATE SHOULD I RETURN?&quot; ↓
      </div>

      {/* 2x2 Virtual Hosts Grid */}
      <div
        style={{
          width: "100%",
          display: "grid",
          gridTemplateColumns: "1fr 1fr",
          gap: 18,
        }}
      >
        {hosts.map((h) => {
          const s = spring({
            frame: Math.max(0, localFrame - h.delay),
            fps,
            config: { damping: 14, stiffness: 220 },
          });
          return (
            <div
              key={h.name}
              style={{
                padding: "24px 22px",
                borderRadius: 20,
                backgroundColor: h.active ? "rgba(16, 185, 129, 0.16)" : "rgba(15, 23, 42, 0.88)",
                border: `2px solid ${h.active ? COLORS.emerald : COLORS.border}`,
                boxShadow: h.active ? "0 0 32px rgba(16, 185, 129, 0.25)" : "none",
                transform: `scale(${0.88 + s * 0.12})`,
                opacity: s,
              }}
            >
              <div style={{ fontFamily: FONTS.mono, fontSize: 23, fontWeight: 800, color: COLORS.text }}>
                {h.name}
              </div>
              <div
                style={{
                  fontFamily: FONTS.mono,
                  fontSize: 17,
                  color: h.active ? COLORS.emerald : COLORS.textMuted,
                  marginTop: 8,
                  fontWeight: 700,
                }}
              >
                {h.active ? `✓ MATCHED VIA SNI · ${h.cert}` : h.cert}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
