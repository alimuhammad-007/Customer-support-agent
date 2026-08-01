# AI Customer Support Agent — Frontend Widget

A floating chat widget (Next.js 15 + TypeScript) that talks to the FastAPI
backend's `/chat` endpoint. Embeddable on any page.

## Design

- **Ink header + warm paper body** — not the generic purple-gradient chatbot look
- **Space Grotesk** (brand/header) + **Inter** (body) + **IBM Plex Mono** (status/timestamps —
  a technical touch fitting an automation product)
- Asymmetric bubble corners instead of literal speech-bubble tails
- "Thinking" state is an amber equalizer animation, not generic bouncing dots
- Empty state uses a terminal-style prompt (`> ask about returns...`) with a blinking cursor

## Setup

```bash
cd frontend
npm install
cp .env.local.example .env.local   # set NEXT_PUBLIC_API_URL to your backend
npm run dev
```

Open http://localhost:3000 — the widget launcher is bottom-right on the demo page.

**Requires the backend running** (see `../backend/README.md`) for the widget to
actually respond — otherwise you'll see a graceful error message in the chat.

## Using the widget on a real page

```tsx
import ChatWidget from "@/components/ChatWidget";

export default function YourPage() {
  return (
    <>
      {/* your page content */}
      <ChatWidget brandName="YourBrand" />
    </>
  );
}
```

## Structure

```
app/
├── layout.tsx          # root layout, loads global styles
├── page.tsx             # demo landing page
├── page.module.css
└── globals.css           # design tokens (colors, fonts)
components/
├── ChatWidget.tsx         # the widget itself
└── ChatWidget.module.css
lib/
└── chatApi.ts              # typed API client — talks to FastAPI /chat
```

## Deployment

Recommended: **Vercel** (zero-config for Next.js).

```bash
npm install -g vercel
vercel
```

Set `NEXT_PUBLIC_API_URL` as an environment variable in the Vercel dashboard,
pointing to your deployed backend URL.
