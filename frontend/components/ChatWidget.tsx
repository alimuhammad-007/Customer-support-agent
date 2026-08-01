"use client";

import { useEffect, useRef, useState } from "react";
import styles from "./ChatWidget.module.css";
import { ChatApiError, getOrCreateSessionId, sendChatMessage, SourceRef } from "@/lib/chatApi";

interface Message {
  id: string;
  role: "user" | "assistant";
  content: string;
  sources?: SourceRef[];
  isError?: boolean;
  timestamp: number;
}

interface ChatWidgetProps {
  brandName?: string;
  /** Starter questions shown in the empty state — tap to send instantly. */
  suggestedQuestions?: string[];
  /** Initial theme; the user can still toggle it from the header. */
  defaultTheme?: "light" | "dark";
}

const DEFAULT_SUGGESTIONS = ["What services do you offer?", "How much does it cost?", "How can I contact you?"];

function formatTime(ts: number): string {
  return new Date(ts).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
}

export default function ChatWidget({
  brandName = "Apex",
  suggestedQuestions = DEFAULT_SUGGESTIONS,
  defaultTheme = "light",
}: ChatWidgetProps) {
  const [isOpen, setIsOpen] = useState(false);
  const [theme, setTheme] = useState<"light" | "dark">(defaultTheme);
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [isSending, setIsSending] = useState(false);
  const sessionIdRef = useRef<string | null>(null);
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (typeof window !== "undefined") {
      sessionIdRef.current = getOrCreateSessionId();
    }
  }, []);

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: "smooth" });
  }, [messages, isSending]);

  async function sendMessage(rawText: string) {
    const text = rawText.trim();
    if (!text || isSending || !sessionIdRef.current) return;

    const userMessage: Message = {
      id: crypto.randomUUID(),
      role: "user",
      content: text,
      timestamp: Date.now(),
    };
    setMessages((prev) => [...prev, userMessage]);
    setInput("");
    setIsSending(true);

    try {
      const response = await sendChatMessage(sessionIdRef.current, text);
      const assistantMessage: Message = {
        id: crypto.randomUUID(),
        role: "assistant",
        content: response.answer,
        sources: response.sources,
        timestamp: Date.now(),
      };
      setMessages((prev) => [...prev, assistantMessage]);
    } catch (err) {
      const isApiError = err instanceof ChatApiError;
      const errorMessage: Message = {
        id: crypto.randomUUID(),
        role: "assistant",
        content: isApiError
          ? "Couldn't reach the support agent right now. Please try again in a moment."
          : "Something went wrong sending that message.",
        isError: true,
        timestamp: Date.now(),
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setIsSending(false);
    }
  }

  function handleKeyDown(e: React.KeyboardEvent<HTMLInputElement>) {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendMessage(input);
    }
  }

  return (
    <>
      {!isOpen && (
        <button
          className={styles.launcher}
          onClick={() => setIsOpen(true)}
          aria-label="Open support chat"
        >
          <svg
            className={styles.launcherIcon}
            width="24"
            height="24"
            viewBox="0 0 24 24"
            fill="none"
          >
            <path
              d="M4 4h16v12H8l-4 4V4z"
              stroke="currentColor"
              strokeWidth="1.8"
              strokeLinejoin="round"
            />
          </svg>
        </button>
      )}

      {isOpen && (
        <div className={styles.panel} data-theme={theme} role="dialog" aria-label="Support chat">
          <div className={styles.header}>
            <div className={styles.headerLeft}>
              <div className={styles.brand}>
                <span className={styles.brandMark} />
                Ask {brandName}
              </div>
              <div className={styles.status}>
                <span className={styles.statusDot} />
                online · replies in seconds
              </div>
            </div>
            <div className={styles.headerActions}>
              <button
                className={styles.themeButton}
                onClick={() => setTheme((t) => (t === "light" ? "dark" : "light"))}
                aria-label={theme === "light" ? "Switch to dark theme" : "Switch to light theme"}
              >
                {theme === "light" ? (
                  <svg width="15" height="15" viewBox="0 0 16 16" fill="none">
                    <path
                      d="M14 8.5A6 6 0 017 1.5a6 6 0 106 7z"
                      stroke="currentColor"
                      strokeWidth="1.4"
                      strokeLinejoin="round"
                    />
                  </svg>
                ) : (
                  <svg width="15" height="15" viewBox="0 0 16 16" fill="none">
                    <circle cx="8" cy="8" r="3.4" stroke="currentColor" strokeWidth="1.4" />
                    <path
                      d="M8 1v1.6M8 13.4V15M15 8h-1.6M2.6 8H1M12.9 3.1l-1.1 1.1M4.2 11.7l-1.1 1.1M12.9 12.9l-1.1-1.1M4.2 4.2L3.1 3.1"
                      stroke="currentColor"
                      strokeWidth="1.4"
                      strokeLinecap="round"
                    />
                  </svg>
                )}
              </button>
              <button
                className={styles.closeButton}
                onClick={() => setIsOpen(false)}
                aria-label="Close chat"
              >
                <svg width="16" height="16" viewBox="0 0 16 16" fill="none">
                  <path
                    d="M3 3l10 10M13 3L3 13"
                    stroke="currentColor"
                    strokeWidth="1.6"
                    strokeLinecap="round"
                  />
                </svg>
              </button>
            </div>
          </div>

          <div className={styles.messages} ref={scrollRef}>
            {messages.length === 0 && (
              <div className={styles.emptyState}>
                <div className={styles.emptyPrompt}>
                  &gt; ask about returns, shipping, hours
                  <span className={styles.cursor} />
                </div>
                <p className={styles.emptyHint}>
                  This assistant answers from the business&apos;s own docs — try a real question.
                </p>
                {!!suggestedQuestions.length && (
                  <div className={styles.suggestions}>
                    {suggestedQuestions.map((q) => (
                      <button
                        key={q}
                        className={styles.suggestionChip}
                        onClick={() => sendMessage(q)}
                      >
                        {q}
                      </button>
                    ))}
                  </div>
                )}
              </div>
            )}

            {messages.map((msg) => (
              <div
                key={msg.id}
                className={`${styles.row} ${msg.role === "user" ? styles.rowUser : styles.rowAssistant}`}
              >
                <div className={styles.rowInner}>
                  {msg.role === "assistant" && !msg.isError && (
                    <span className={styles.avatarMark} aria-hidden="true" />
                  )}
                  {msg.isError ? (
                    <div className={styles.errorBubble}>{msg.content}</div>
                  ) : (
                    <div
                      className={`${styles.bubble} ${
                        msg.role === "user" ? styles.bubbleUser : styles.bubbleAssistant
                      }`}
                    >
                      {msg.content}
                    </div>
                  )}
                </div>
                {!!msg.sources?.length && (
                  <div className={styles.sources}>
                    {msg.sources.map((s, i) => (
                      <span key={i} className={styles.sourceChip}>
                        {s.source}
                      </span>
                    ))}
                  </div>
                )}
                <div className={styles.timestamp}>{formatTime(msg.timestamp)}</div>
              </div>
            ))}

            {isSending && (
              <div className={`${styles.row} ${styles.rowAssistant}`}>
                <div className={styles.rowInner}>
                  <span className={styles.avatarMark} aria-hidden="true" />
                  <div className={styles.thinkingBubble} aria-label="Assistant is typing">
                    <span className={styles.eqBar} />
                    <span className={styles.eqBar} />
                    <span className={styles.eqBar} />
                  </div>
                </div>
              </div>
            )}
          </div>

          <div className={styles.inputBar}>
            <input
              className={styles.textInput}
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="Type your question…"
              aria-label="Message"
              disabled={isSending}
            />
            <button
              className={styles.sendButton}
              onClick={() => sendMessage(input)}
              disabled={isSending || !input.trim()}
              aria-label="Send message"
            >
              <svg width="16" height="16" viewBox="0 0 16 16" fill="none">
                <path
                  d="M2 8h11M8 3l5 5-5 5"
                  stroke="var(--ink)"
                  strokeWidth="1.8"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                />
              </svg>
            </button>
          </div>
        </div>
      )}
    </>
  );
}
