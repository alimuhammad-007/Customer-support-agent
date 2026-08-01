"use client";

import { useEffect, useState } from "react";
import styles from "./AiNetworkGraphic.module.css";

/**
 * Hero graphic — a small "robot" core (blinking eyes + a talking waveform
 * mouth, reusing the same equalizer motif as the widget's thinking state
 * for visual consistency) at the center of a diagram of the product's
 * real architecture: RAG docs, Web, WhatsApp, n8n, each connected with an
 * animated signal pulse. Not decoration for its own sake — it's what the
 * system actually does, personified.
 */
export default function AiNetworkGraphic() {
  const [animate, setAnimate] = useState(true);

  useEffect(() => {
    const query = window.matchMedia("(prefers-reduced-motion: reduce)");
    setAnimate(!query.matches);
  }, []);

  const nodes = [
    { key: "rag", x: 230, y: 68, label: "RAG DOCS" },
    { key: "web", x: 402, y: 230, label: "WEB" },
    { key: "wa", x: 230, y: 392, label: "WHATSAPP" },
    { key: "n8n", x: 58, y: 230, label: "N8N" },
  ];

  const mouthHeights = [4, 14, 6, 14, 4];
  const mouthYs = mouthHeights.map((h) => 244 - h / 2);
  const mouthValues = mouthHeights.join(";");
  const mouthYValues = mouthYs.join(";");

  return (
    <div className={styles.wrap} aria-hidden="true">
      <svg viewBox="0 0 460 460" className={styles.svg}>
        <defs>
          <radialGradient id="coreGlow" cx="50%" cy="50%" r="50%">
            <stop offset="0%" stopColor="#c9762c" stopOpacity="0.55" />
            <stop offset="100%" stopColor="#c9762c" stopOpacity="0" />
          </radialGradient>
        </defs>

        {/* connecting lines */}
        {nodes.map((n) => (
          <line
            key={`line-${n.key}`}
            x1={230}
            y1={230}
            x2={n.x}
            y2={n.y}
            className={styles.line}
          />
        ))}

        {/* traveling signal pulses */}
        {animate &&
          nodes.map((n, i) => (
            <circle key={`pulse-${n.key}`} r="3" className={styles.pulse}>
              <animateMotion
                dur="3s"
                begin={`${i * 0.7}s`}
                repeatCount="indefinite"
                path={`M230,230 L${n.x},${n.y}`}
              />
              <animate
                attributeName="opacity"
                values="0;1;1;0"
                keyTimes="0;0.1;0.85;1"
                dur="3s"
                begin={`${i * 0.7}s`}
                repeatCount="indefinite"
              />
            </circle>
          ))}

        {/* robot core */}
        <circle cx="230" cy="230" r="70" fill="url(#coreGlow)" />
        <circle cx="230" cy="230" r="30" className={styles.coreRing} />
        <circle cx="230" cy="230" r="30" className={styles.core}>
          {animate && (
            <animate attributeName="r" values="28;32;28" dur="2.8s" repeatCount="indefinite" />
          )}
        </circle>

        {/* eyes */}
        {[222, 238].map((ex, i) => (
          <circle key={`eye-${i}`} cx={ex} cy={222} r="2.2" className={styles.eye}>
            {animate && (
              <animate
                attributeName="opacity"
                values="1;1;0.1;1;1"
                keyTimes="0;0.85;0.9;0.95;1"
                dur="3.6s"
                begin={`${i * 0.15}s`}
                repeatCount="indefinite"
              />
            )}
          </circle>
        ))}

        {/* talking mouth — same equalizer language as the widget's thinking state */}
        {[222, 230, 238].map((bx, i) => (
          <rect
            key={`mouth-${i}`}
            x={bx - 1.5}
            width="3"
            rx="1.5"
            y={mouthYs[0]}
            height={mouthHeights[0]}
            className={styles.mouthBar}
          >
            {animate && (
              <>
                <animate
                  attributeName="height"
                  values={mouthValues}
                  dur="1.6s"
                  begin={`${i * 0.2}s`}
                  repeatCount="indefinite"
                />
                <animate
                  attributeName="y"
                  values={mouthYValues}
                  dur="1.6s"
                  begin={`${i * 0.2}s`}
                  repeatCount="indefinite"
                />
              </>
            )}
          </rect>
        ))}

        {/* outer nodes */}
        {nodes.map((n, i) => (
          <g key={n.key}>
            <circle cx={n.x} cy={n.y} r="14" className={styles.node}>
              {animate && (
                <animate
                  attributeName="r"
                  values="13;15;13"
                  dur="2.4s"
                  begin={`${i * 0.3}s`}
                  repeatCount="indefinite"
                />
              )}
            </circle>
            <text
              x={n.x}
              y={n.y + (n.key === "rag" ? -24 : n.key === "wa" ? 30 : 5)}
              textAnchor="middle"
              className={styles.label}
            >
              {n.label}
            </text>
          </g>
        ))}
      </svg>
    </div>
  );
}
