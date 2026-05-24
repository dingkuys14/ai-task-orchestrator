export const metadata = {
  title: "AI Task Orchestrator — Multi-Agent Pipeline",
  description: "Real-time multi-agent task orchestration dashboard",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body style={{ margin: 0, fontFamily: "'JetBrains Mono', monospace", background: "#0a0a0a", color: "#e0e0e0" }}>
        {children}
      </body>
    </html>
  );
}
