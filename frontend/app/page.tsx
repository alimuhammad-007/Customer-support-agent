import ChatWidget from "@/components/ChatWidget";
import AiNetworkGraphic from "@/components/AiNetworkGraphic";
import styles from "./page.module.css";

export default function Home() {
  return (
    <main className={styles.main}>
      <div className={styles.row}>
        <div className={styles.content}>
          <div className={styles.status}>
            <span className={styles.statusDot} />
            system online
          </div>
          <span className={styles.eyebrow}>Apex Automation — Demo</span>
          <h1 className={styles.title}>AI Customer Support Agent</h1>
          <p className={styles.description}>
            A RAG-powered support assistant that answers from your own docs — deployed on
            your website and WhatsApp from a single backend. Open the chat in the corner
            and ask about returns, shipping, or support hours.
          </p>

          <div className={styles.tags}>
            <span className={styles.tag}>Next.js</span>
            <span className={styles.tag}>FastAPI</span>
            <span className={styles.tag}>Supabase + pgvector</span>
            <span className={styles.tag}>Groq · LLaMA 3.3</span>
            <span className={styles.tag}>WhatsApp Business API</span>
          </div>
        </div>

        <AiNetworkGraphic />
      </div>

      <ChatWidget brandName="Apex" defaultTheme="dark" />
    </main>
  );
}
