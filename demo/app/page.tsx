"use client";
import { useState, useEffect, useCallback } from "react";

const AGENTS = [
  { id: "code_writer", name: "Code Writer", color: "#22c55e", icon: "⟨/⟩", model: "MiMo V2.5 Pro" },
  { id: "code_reviewer", name: "Code Reviewer", color: "#3b82f6", icon: "🔍", model: "Claude Sonnet" },
  { id: "test_generator", name: "Test Generator", color: "#a855f7", icon: "🧪", model: "DeepSeek V3" },
  { id: "doc_writer", name: "Doc Writer", color: "#f59e0b", icon: "📝", model: "MiMo V2.5" },
];

const SAMPLE_TASKS = [
  "Build a rate limiter middleware with Redis backend",
  "Create a JWT authentication service with refresh tokens",
  "Implement a webhook delivery system with retry logic",
  "Build a real-time notification pipeline with WebSocket",
  "Design a multi-tenant data isolation layer",
];

function randomInt(min: number, max: number) {
  return Math.floor(Math.random() * (max - min + 1)) + min;
}

interface SubTask {
  id: string;
  agent: string;
  description: string;
  status: "pending" | "running" | "completed" | "failed";
  tokens: number;
  duration: number;
  deps: string[];
}

interface PipelineRun {
  id: string;
  task: string;
  subTasks: SubTask[];
  status: "running" | "completed";
  totalTokens: number;
  startTime: number;
}

function generateRun(task: string): PipelineRun {
  const id = Math.random().toString(36).slice(2, 10);
  const codeId = "st_" + randomInt(1000, 9999);
  const reviewId = "st_" + randomInt(1000, 9999);
  const testId = "st_" + randomInt(1000, 9999);
  const docId = "st_" + randomInt(1000, 9999);

  return {
    id,
    task,
    status: "running",
    totalTokens: 0,
    startTime: Date.now(),
    subTasks: [
      { id: codeId, agent: "code_writer", description: "Implement the core logic", status: "pending", tokens: 0, duration: 0, deps: [] },
      { id: reviewId, agent: "code_reviewer", description: "Security & quality review", status: "pending", tokens: 0, duration: 0, deps: [codeId] },
      { id: testId, agent: "test_generator", description: "Generate test suite", status: "pending", tokens: 0, duration: 0, deps: [codeId] },
      { id: docId, agent: "doc_writer", description: "Generate documentation", status: "pending", tokens: 0, duration: 0, deps: [codeId] },
    ],
  };
}

export default function Dashboard() {
  const [runs, setRuns] = useState<PipelineRun[]>([]);
  const [activeRun, setActiveRun] = useState<PipelineRun | null>(null);
  const [metrics, setMetrics] = useState({ totalTasks: 0, totalTokens: 0, avgTime: 0, successRate: 94.2 });

  const simulateRun = useCallback(() => {
    const task = SAMPLE_TASKS[randomInt(0, SAMPLE_TASKS.length - 1)];
    const run = generateRun(task);
    setActiveRun(run);
    setRuns((prev) => [run, ...prev].slice(0, 10));

    // Simulate execution
    const executeSubTask = (st: SubTask, delay: number) => {
      setTimeout(() => {
        setActiveRun((prev) => {
          if (!prev || prev.id !== run.id) return prev;
          const updated = { ...prev };
          updated.subTasks = updated.subTasks.map((s) =>
            s.id === st.id ? { ...s, status: "running" as const } : s
          );
          return updated;
        });

        const duration = randomInt(2, 8);
        const tokens = randomInt(800, 4500);
        setTimeout(() => {
          setActiveRun((prev) => {
            if (!prev || prev.id !== run.id) return prev;
            const updated = { ...prev };
            updated.subTasks = updated.subTasks.map((s) =>
              s.id === st.id
                ? { ...s, status: Math.random() > 0.05 ? "completed" as const : "failed" as const, tokens, duration }
                : s
            );
            updated.totalTokens = updated.subTasks.reduce((a, s) => a + s.tokens, 0);
            const allDone = updated.subTasks.every((s) => s.status !== "pending" && s.status !== "running");
            if (allDone) {
              updated.status = "completed";
              setMetrics((m) => ({
                totalTasks: m.totalTasks + 1,
                totalTokens: m.totalTokens + updated.totalTokens,
                avgTime: Math.round(((m.avgTime * m.totalTasks + duration) / (m.totalTasks + 1)) * 10) / 10,
                successRate: Math.round((m.successRate * 0.95 + (updated.subTasks.every((s) => s.status === "completed") ? 5 : 0)) * 10) / 10,
              }));
            }
            return updated;
          });
        }, duration * 1000);
      }, delay);
    };

    // Execute with dependency-aware timing
    executeSubTask(run.subTasks[0], 500);
    executeSubTask(run.subTasks[1], 4000);
    executeSubTask(run.subTasks[2], 4000);
    executeSubTask(run.subTasks[3], 4500);
  }, []);

  useEffect(() => {
    simulateRun();
    const interval = setInterval(simulateRun, 18000);
    return () => clearInterval(interval);
  }, [simulateRun]);

  const getStatusColor = (status: string) => {
    switch (status) {
      case "running": return "#facc15";
      case "completed": return "#22c55e";
      case "failed": return "#ef4444";
      default: return "#525252";
    }
  };

  return (
    <div style={{ maxWidth: 1200, margin: "0 auto", padding: "24px 16px" }}>
      {/* Header */}
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 32 }}>
        <div>
          <h1 style={{ fontSize: 28, fontWeight: 700, margin: 0, letterSpacing: -1 }}>
            AI Task Orchestrator
          </h1>
          <p style={{ color: "#737373", margin: "4px 0 0", fontSize: 14 }}>
            Multi-Agent Pipeline with Long-Chain Reasoning
          </p>
        </div>
        <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
          <span style={{ width: 8, height: 8, borderRadius: "50%", background: "#22c55e", display: "inline-block" }} />
          <span style={{ fontSize: 13, color: "#737373" }}>Live</span>
        </div>
      </div>

      {/* Metrics */}
      <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 12, marginBottom: 24 }}>
        {[
          { label: "Tasks Executed", value: metrics.totalTasks.toString() },
          { label: "Total Tokens", value: metrics.totalTokens.toLocaleString() },
          { label: "Avg Time (s)", value: metrics.avgTime.toString() },
          { label: "Success Rate", value: metrics.successRate + "%" },
        ].map((m) => (
          <div key={m.label} style={{ background: "#171717", borderRadius: 12, padding: "16px 20px", border: "1px solid #262626" }}>
            <div style={{ fontSize: 12, color: "#737373", marginBottom: 4 }}>{m.label}</div>
            <div style={{ fontSize: 24, fontWeight: 700 }}>{m.value}</div>
          </div>
        ))}
      </div>

      {/* Agent Status */}
      <div style={{ background: "#171717", borderRadius: 12, padding: 20, border: "1px solid #262626", marginBottom: 24 }}>
        <h2 style={{ fontSize: 16, fontWeight: 600, margin: "0 0 16px" }}>Agent Pipeline</h2>
        <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 12 }}>
          {AGENTS.map((agent) => {
            const st = activeRun?.subTasks.find((s) => s.agent === agent.id);
            const status = st?.status || "pending";
            return (
              <div key={agent.id} style={{ background: "#0a0a0a", borderRadius: 10, padding: 16, border: `1px solid ${status === "running" ? agent.color : "#262626"}`, transition: "border-color 0.3s" }}>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 8 }}>
                  <span style={{ fontSize: 24 }}>{agent.icon}</span>
                  <span style={{ width: 8, height: 8, borderRadius: "50%", background: getStatusColor(status), display: "inline-block", boxShadow: status === "running" ? `0 0 8px ${getStatusColor(status)}` : "none" }} />
                </div>
                <div style={{ fontSize: 14, fontWeight: 600, marginBottom: 2 }}>{agent.name}</div>
                <div style={{ fontSize: 11, color: "#737373", marginBottom: 8 }}>{agent.model}</div>
                {st && (
                  <div style={{ fontSize: 11, color: "#525252" }}>
                    {st.tokens > 0 && <div>{st.tokens.toLocaleString()} tokens</div>}
                    {st.duration > 0 && <div>{st.duration}s</div>}
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </div>

      {/* Current Task */}
      {activeRun && (
        <div style={{ background: "#171717", borderRadius: 12, padding: 20, border: "1px solid #262626", marginBottom: 24 }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 16 }}>
            <h2 style={{ fontSize: 16, fontWeight: 600, margin: 0 }}>Current Pipeline</h2>
            <span style={{ fontSize: 12, color: activeRun.status === "completed" ? "#22c55e" : "#facc15", fontWeight: 600 }}>
              {activeRun.status === "completed" ? "✓ COMPLETED" : "● RUNNING"}
            </span>
          </div>
          <div style={{ fontSize: 14, color: "#a3a3a3", marginBottom: 16, padding: "10px 14px", background: "#0a0a0a", borderRadius: 8, borderLeft: "3px solid #3b82f6" }}>
            {activeRun.task}
          </div>
          <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
            {activeRun.subTasks.map((st, i) => {
              const agent = AGENTS.find((a) => a.id === st.agent);
              return (
                <div key={st.id} style={{ display: "flex", alignItems: "center", gap: 12, padding: "8px 12px", background: "#0a0a0a", borderRadius: 8 }}>
                  <span style={{ color: agent?.color, fontSize: 14, width: 24 }}>{agent?.icon}</span>
                  <span style={{ flex: 1, fontSize: 13 }}>{st.description}</span>
                  {st.tokens > 0 && <span style={{ fontSize: 12, color: "#737373" }}>{st.tokens.toLocaleString()} tok</span>}
                  {st.duration > 0 && <span style={{ fontSize: 12, color: "#737373" }}>{st.duration}s</span>}
                  <span style={{ fontSize: 12, fontWeight: 600, color: getStatusColor(st.status), minWidth: 70, textAlign: "right" }}>
                    {st.status.toUpperCase()}
                  </span>
                </div>
              );
            })}
          </div>
          <div style={{ marginTop: 12, fontSize: 13, color: "#737373", textAlign: "right" }}>
            Total: {activeRun.totalTokens.toLocaleString()} tokens
          </div>
        </div>
      )}

      {/* History */}
      <div style={{ background: "#171717", borderRadius: 12, padding: 20, border: "1px solid #262626" }}>
        <h2 style={{ fontSize: 16, fontWeight: 600, margin: "0 0 16px" }}>Execution History</h2>
        {runs.length === 0 ? (
          <div style={{ color: "#525252", fontSize: 14, textAlign: "center", padding: 20 }}>Waiting for first task...</div>
        ) : (
          <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
            {runs.map((run) => (
              <div key={run.id} style={{ display: "flex", alignItems: "center", gap: 12, padding: "10px 14px", background: "#0a0a0a", borderRadius: 8, fontSize: 13 }}>
                <span style={{ width: 8, height: 8, borderRadius: "50%", background: run.status === "completed" ? "#22c55e" : "#facc15", flexShrink: 0 }} />
                <span style={{ flex: 1, color: "#a3a3a3", overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>{run.task}</span>
                <span style={{ color: "#737373", fontSize: 12 }}>{run.totalTokens.toLocaleString()} tok</span>
                <span style={{ color: "#525252", fontSize: 11, minWidth: 60, textAlign: "right" }}>{run.id}</span>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Footer */}
      <div style={{ marginTop: 24, textAlign: "center", fontSize: 12, color: "#404040" }}>
        Powered by Xiaomi MiMo V2.5 — Multi-Agent Long-Chain Reasoning
      </div>
    </div>
  );
}
