"use client";

import { useEffect, useRef, useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import {
  Activity, ArrowUp, Bot, BrainCircuit, Check, ChevronDown,
  CircleHelp, FileText, GitBranch, Globe2, Loader2, Menu,
  Network, Paperclip, Plus, Search, ShieldCheck, Sparkles,
  UploadCloud, X, Zap
} from "lucide-react";

type Citation = {
  citation_id?: number;
  filename?: string;
  document_id?: string;
  chunk_id?: string;
  rerank_score?: number;
  text?: string;
};

type Claim = {
  source_entity?: string;
  relation_type?: string;
  target_entity?: string;
  evidence?: string;
  claim_id?: string;
};

type Message = {
  role: "user" | "assistant";
  content: string;
  citations?: Citation[];
  claims?: Claim[];
  strategy?: string;
  validation?: boolean;
  retryCount?: number;
};

type DocumentInfo = {
  filename?: string;
  total_chunks?: number;
  total_entities?: number;
  total_relationships?: number;
  status?: string;
  document_id?: string;
};

const suggestions = [
  "What does GraphRAG use to improve retrieval?",
  "Explain the relationship between AI and machine learning.",
  "Summarize the uploaded documents.",
];

export default function Home() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [documents, setDocuments] = useState<DocumentInfo[]>([]);
  const [activeTab, setActiveTab] = useState("chat");
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [error, setError] = useState("");
  const fileRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    async function loadDocuments() {
      try {
        const response = await fetch("/api/documents", { cache: "no-store" });
        if (!response.ok) throw new Error("Document library unavailable");
        const data = await response.json();
        setDocuments(data.documents || []);
      } catch (error) {
        console.error("Could not load document library:", error);
      }
    }

    loadDocuments();
  }, []);

  async function sendMessage(value = input) {
    const question = value.trim();
    if (!question || loading) return;

    setInput("");
    setError("");
    setMessages((old) => [...old, { role: "user", content: question }]);
    setLoading(true);

    try {
      const response = await fetch("/api/query", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query: question, limit: 5, candidate_limit: 10 }),
      });
      const data = await response.json();

      if (!response.ok) throw new Error(data.detail || "Query failed.");

      setMessages((old) => [
        ...old,
        {
          role: "assistant",
          content: data.answer || "No answer was returned.",
          citations: data.citations || [],
          claims: data.graph_claims || [],
          strategy: data.strategy,
          validation: data.agentic_workflow?.citation_validation?.valid,
          retryCount: data.agentic_workflow?.retry_count ?? 0,
        },
      ]);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Something went wrong.");
    } finally {
      setLoading(false);
    }
  }

  async function uploadFile(file?: File) {
    if (!file) return;
    setUploading(true);
    setError("");

    const form = new FormData();
    form.append("file", file);

    try {
      const response = await fetch("/api/upload", { method: "POST", body: form });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Upload failed.");

      const libraryResponse = await fetch("/api/documents", { cache: "no-store" });
      if (libraryResponse.ok) {
        const libraryData = await libraryResponse.json();
        setDocuments(libraryData.documents || []);
      }
    } catch (e) {
      setError(e instanceof Error ? e.message : "Upload failed.");
    } finally {
      setUploading(false);
      if (fileRef.current) fileRef.current.value = "";
    }
  }

  const latestClaims = [...messages]
    .reverse()
    .find((m) => m.role === "assistant" && (m.claims?.length ?? 0) > 0)?.claims || [];

  return (
    <main className="flex h-screen overflow-hidden bg-[#080b12] text-slate-100">
      <aside className={`${sidebarOpen ? "w-[260px]" : "w-0"} hidden md:flex flex-col border-r border-white/[0.07] bg-[#0b0f18] transition-all duration-300 overflow-hidden shrink-0`}>
        <div className="flex h-[76px] items-center gap-3 px-6 border-b border-white/[0.06]">
          <div className="brand-mark"><Network size={20} /></div>
          <div>
            <div className="font-bold tracking-[0.16em] text-[15px]">Adi-Nexas</div>
            <div className="text-[9px] tracking-[0.23em] text-slate-500">AI KNOWLEDGE ENGINE</div>
          </div>
        </div>

        <div className="p-4">
          <button onClick={() => { setMessages([]); setError(""); }} className="flex w-full items-center gap-2 rounded-xl bg-indigo-500/10 border border-indigo-400/20 px-4 py-3 text-sm text-indigo-200 hover:bg-indigo-500/20 transition">
            <Plus size={16} /> New conversation
          </button>
        </div>

        <div className="px-4 pt-3">
          <p className="section-label">WORKSPACE</p>
          <button onClick={() => setActiveTab("chat")} className={`nav-item ${activeTab === "chat" ? "nav-active" : ""}`}>
            <Bot size={17} /> AI Assistant
          </button>
          <button onClick={() => setActiveTab("graph")} className={`nav-item ${activeTab === "graph" ? "nav-active" : ""}`}>
            <GitBranch size={17} /> Knowledge Graph
          </button>
          <button onClick={() => setActiveTab("documents")} className={`nav-item ${activeTab === "documents" ? "nav-active" : ""}`}>
            <FileText size={17} /> Documents
            <span className="ml-auto text-xs text-slate-500">{documents.length}</span>
          </button>
        </div>

        <div className="mt-8 px-4">
          <p className="section-label">SYSTEM MODULES</p>
          <div className="module-row"><BrainCircuit size={15} /><span>Adaptive Retrieval</span><span className="status-dot" /></div>
          <div className="module-row"><Network size={15} /><span>Graph Engine</span><span className="status-dot" /></div>
          <div className="module-row"><ShieldCheck size={15} /><span>Evidence Validation</span><span className="status-dot" /></div>
          <div className="module-row"><Sparkles size={15} /><span>Gemini Generation</span><span className="status-dot" /></div>
        </div>

        <div className="mt-auto p-4">
          <div className="rounded-xl border border-white/[0.07] bg-white/[0.025] p-3">
            <div className="flex items-center gap-2 text-xs font-medium"><Activity size={14} className="text-emerald-400" /> System overview</div>
            <div className="mt-3 flex justify-between text-[11px] text-slate-500"><span>Backend</span><span className="text-emerald-400">Configured</span></div>
            <div className="mt-1 flex justify-between text-[11px] text-slate-500"><span>Architecture</span><span>Agentic GraphRAG</span></div>
          </div>
          <p className="mt-4 text-center text-[10px] text-slate-600">ADI-NEXAS · RESEARCH BUILD 0.2.0</p>
        </div>
      </aside>

      <section className="flex min-w-0 flex-1 flex-col">
        <header className="flex h-[76px] shrink-0 items-center justify-between border-b border-white/[0.07] px-5 md:px-8">
          <div className="flex items-center gap-3">
            <button onClick={() => setSidebarOpen(!sidebarOpen)} className="icon-button"><Menu size={18} /></button>
            <div>
              <div className="text-sm font-semibold">{activeTab === "chat" ? "AI Assistant" : activeTab === "graph" ? "Knowledge Graph" : "Document Library"}</div>
              <div className="mt-1 text-[10px] text-slate-500">Agentic multilingual retrieval workspace</div>
            </div>
          </div>
          <div className="flex items-center gap-3">
            <div className="hidden sm:flex items-center gap-2 rounded-full border border-emerald-500/20 bg-emerald-500/[0.06] px-3 py-1.5 text-[10px] text-emerald-400">
              <span className="status-dot" /> ADI-NEXAS WORKSPACE
            </div>
            <div className="flex h-8 w-8 items-center justify-center rounded-full border border-indigo-400/30 bg-indigo-500/15 text-xs font-semibold text-indigo-200">N</div>
          </div>
        </header>

        {activeTab === "chat" && (
          <div className="flex min-h-0 flex-1 flex-col">
            <div className="flex-1 overflow-y-auto">
              {messages.length === 0 ? (
                <div className="mx-auto flex min-h-full max-w-4xl flex-col justify-center px-5 py-12">
                  <div className="mb-7 flex items-center gap-2 text-[10px] tracking-[0.22em] text-indigo-300"><Sparkles size={14} /> INTELLIGENCE, CONNECTED</div>
                  <h1 className="max-w-2xl text-4xl font-semibold leading-[1.15] tracking-tight md:text-6xl">Ask beyond the <span className="gradient-text">surface.</span></h1>
                  <p className="mt-5 max-w-xl text-sm leading-7 text-slate-400">Explore your documents through adaptive retrieval, knowledge graphs and evidence-grounded AI answers.</p>
                  <div className="mt-12 grid gap-3 md:grid-cols-3">
                    {suggestions.map((s, i) => (
                      <button key={s} onClick={() => sendMessage(s)} className="suggestion-card text-left">
                        <div className="mb-5 flex h-8 w-8 items-center justify-center rounded-lg bg-indigo-500/10 text-indigo-300">{i === 0 ? <Search size={16}/> : i === 1 ? <GitBranch size={16}/> : <FileText size={16}/>}</div>
                        <p className="text-xs leading-5 text-slate-300">{s}</p>
                        <ArrowUp size={14} className="mt-4 rotate-45 text-slate-600"/>
                      </button>
                    ))}
                  </div>
                  <div className="mt-8 flex flex-wrap gap-5 text-[10px] text-slate-600">
                    <span className="flex items-center gap-1.5"><Globe2 size={12}/> Multilingual</span>
                    <span className="flex items-center gap-1.5"><Network size={12}/> Graph-enhanced</span>
                    <span className="flex items-center gap-1.5"><ShieldCheck size={12}/> Evidence-aware</span>
                  </div>
                </div>
              ) : (
                <div className="mx-auto max-w-4xl space-y-8 px-5 py-9">
                  {messages.map((m, i) => (
                    <div key={i} className="flex gap-4">
                      <div className={`mt-1 flex h-8 w-8 shrink-0 items-center justify-center rounded-lg ${m.role === "assistant" ? "bg-indigo-500/15 text-indigo-300" : "bg-white/[0.08] text-slate-300"}`}>
                        {m.role === "assistant" ? <Sparkles size={16}/> : <span className="text-xs font-bold">Y</span>}
                      </div>
                      <div className="min-w-0 flex-1">
                        <div className="mb-2 text-xs font-semibold text-slate-300">{m.role === "assistant" ? "Adi-Nexas" : "YOU"}</div>
                        <div className="answer-markdown text-[14px] leading-7 text-slate-200">
                          <ReactMarkdown
                            remarkPlugins={[remarkGfm]}
                            components={{
                              h1: ({children}) => <h1 className="mb-4 mt-6 text-2xl font-semibold text-white">{children}</h1>,
                              h2: ({children}) => <h2 className="mb-3 mt-6 text-xl font-semibold text-white">{children}</h2>,
                              h3: ({children}) => <h3 className="mb-2 mt-5 text-base font-semibold text-white">{children}</h3>,
                              p: ({children}) => <p className="mb-3 leading-7 text-slate-300">{children}</p>,
                              strong: ({children}) => <strong className="font-semibold text-white">{children}</strong>,
                              ul: ({children}) => <ul className="mb-4 ml-5 list-disc space-y-2 text-slate-300">{children}</ul>,
                              ol: ({children}) => <ol className="mb-4 ml-5 list-decimal space-y-2 text-slate-300">{children}</ol>,
                              li: ({children}) => <li className="pl-1">{children}</li>,
                              blockquote: ({children}) => <blockquote className="my-4 border-l-2 border-indigo-400 pl-4 text-slate-400">{children}</blockquote>,
                              code: ({children}) => <code className="rounded bg-white/10 px-1.5 py-0.5 text-indigo-200">{children}</code>,
                            }}
                          >
                            {m.content.replace(/\\([*_`#>])/g, "$1")}
                          </ReactMarkdown>
                        </div>
                        {m.role === "assistant" && (
                          <>
                            <div className="mt-3 flex flex-wrap gap-2">
                              <span className="meta-chip"><ShieldCheck size={11}/> {m.validation ? "Citation references checked" : "Citation check unavailable"}</span>
                            </div>
                            {!!m.citations?.length && (
                              <div className="mt-5 rounded-xl border border-white/[0.07] bg-white/[0.02] p-4">
                                <div className="mb-3 flex items-center gap-2 text-[10px] font-semibold tracking-widest text-slate-400"><FileText size={13}/> SOURCES</div>
                                {m.citations.map((c, j) => (
                                  <div key={j} className="border-t border-white/[0.06] py-3 first:border-0 first:pt-0 last:pb-0">
                                    <div className="flex items-center gap-3 text-xs">
                                      <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-md bg-indigo-500/15 text-indigo-200">{c.citation_id ?? j + 1}</span>
                                      <span className="truncate text-slate-200">{c.filename || "Source document"}</span>
                                    </div>
                                  </div>
                                ))}
                              </div>
                            )}
                            {!!m.claims?.length && (
                              <div className="mt-4 rounded-xl border border-indigo-400/15 bg-indigo-500/[0.035] p-4">
                                <div className="mb-3 flex items-center gap-2 text-[10px] font-semibold tracking-widest text-indigo-200"><GitBranch size={13}/> GRAPH EVIDENCE</div>
                                <div className="space-y-2">
                                  {m.claims.map((claim, j) => (
                                    <div key={j} className="flex flex-wrap items-center gap-2 text-xs">
                                      <span className="rounded-md bg-white/[0.06] px-2 py-1 text-slate-200">{claim.source_entity}</span>
                                      <span className="text-indigo-300">— {claim.relation_type} →</span>
                                      <span className="rounded-md bg-white/[0.06] px-2 py-1 text-slate-200">{claim.target_entity}</span>
                                    </div>
                                  ))}
                                </div>
                              </div>
                            )}
                          </>
                        )}
                      </div>
                    </div>
                  ))}
                  {loading && <div className="flex items-center gap-3 pl-12 text-xs text-indigo-300"><Loader2 size={15} className="animate-spin"/> Adi-Nexas is retrieving and reasoning...</div>}
                  <div id="bottom" />
                </div>
              )}
            </div>

            <div className="mx-auto w-full max-w-4xl shrink-0 px-5 pb-5 pt-3">
              {error && <div className="mb-3 flex items-center justify-between rounded-lg border border-red-400/20 bg-red-500/10 px-3 py-2 text-xs text-red-300">{error}<button onClick={() => setError("")}><X size={14}/></button></div>}
              <div className="input-shell">
                <textarea value={input} onChange={(e) => setInput(e.target.value)} onKeyDown={(e) => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); sendMessage(); } }} placeholder="Ask Adi-Nexas anything about your knowledge base..." rows={2} className="w-full resize-none bg-transparent px-4 pt-4 text-sm text-slate-200 outline-none placeholder:text-slate-600"/>
                <div className="flex items-center justify-between px-3 pb-3">
                  <div className="flex items-center gap-2">
                    <button onClick={() => fileRef.current?.click()} className="icon-button" title="Upload document"><Paperclip size={16}/></button>
                    <span className="text-[10px] text-slate-600">Shift + Enter for new line</span>
                  </div>
                  <button disabled={!input.trim() || loading} onClick={() => sendMessage()} className="send-button"><ArrowUp size={17}/></button>
                </div>
              </div>
              <p className="mt-3 text-center text-[10px] text-slate-600">AI-generated responses can be inaccurate. Verify important information against the cited sources.</p>
            </div>
          </div>
        )}

        {activeTab === "documents" && (
          <div className="flex-1 overflow-y-auto p-6 md:p-10">
            <div className="mx-auto max-w-4xl">
              <h1 className="text-2xl font-semibold">Document library</h1>
              <p className="mt-2 text-sm text-slate-500">Upload documents to build your searchable knowledge base.</p>
              <button onClick={() => fileRef.current?.click()} className="upload-zone mt-8 flex w-full flex-col items-center justify-center py-14">
                {uploading ? <Loader2 className="animate-spin text-indigo-300" size={30}/> : <UploadCloud size={30} className="text-indigo-300"/>}
                <span className="mt-4 text-sm font-medium">{uploading ? "Processing document..." : "Click to upload a document"}</span>
                <span className="mt-2 text-xs text-slate-500">PDF, DOCX or TXT · Max 20 MB</span>
              </button>
              <h2 className="mb-3 mt-9 text-xs font-semibold tracking-widest text-slate-400">UPLOADED DOCUMENTS ({documents.length})</h2>
              {documents.length === 0 ? <div className="rounded-xl border border-white/[0.06] p-8 text-center text-xs text-slate-600">No documents uploaded in this session.</div> : documents.map((d, i) => (
                <div key={i} className="mb-2 flex items-center gap-3 rounded-xl border border-white/[0.07] bg-white/[0.02] p-4">
                  <FileText size={20} className="text-indigo-300"/>
                  <div className="min-w-0 flex-1"><p className="truncate text-sm">{d.filename}</p><p className="mt-1 text-[10px] text-slate-500">{d.total_chunks ?? 0} chunks · {d.total_entities ?? 0} entities · {d.total_relationships ?? 0} relationships</p></div>
                  <span className="text-[10px] text-emerald-400">{d.status || "completed"}</span>
                </div>
              ))}
            </div>
          </div>
        )}

        {activeTab === "graph" && (
          <div className="flex-1 overflow-y-auto p-6 md:p-10">
            <div className="mx-auto max-w-5xl">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div><h1 className="text-2xl font-semibold">Knowledge graph</h1><p className="mt-2 text-sm text-slate-500">Entity relationships from retrieved evidence.</p></div>
                <span className="meta-chip"><GitBranch size={12}/> {latestClaims.length} latest claims</span>
              </div>
              {latestClaims.length ? (
                <div className="mt-8 grid gap-3 md:grid-cols-2">
                  {latestClaims.map((c, i) => (
                    <div key={i} className="rounded-xl border border-white/[0.07] bg-white/[0.025] p-5">
                      <div className="flex items-center gap-2 text-sm"><span className="rounded-lg bg-indigo-500/15 px-3 py-2 text-indigo-200">{c.source_entity}</span></div>
                      <div className="my-3 pl-4 text-xs text-indigo-300">↓ {c.relation_type}</div>
                      <div className="rounded-lg bg-white/[0.05] px-3 py-2 text-sm text-slate-200">{c.target_entity}</div>
                      {c.evidence && <p className="mt-4 border-t border-white/[0.06] pt-3 text-xs leading-5 text-slate-500">“{c.evidence}”</p>}
                    </div>
                  ))}
                </div>
              ) : <div className="mt-8 rounded-2xl border border-dashed border-white/[0.12] p-14 text-center"><Network size={32} className="mx-auto text-slate-600"/><p className="mt-4 text-sm text-slate-300">No graph evidence loaded yet.</p><p className="mt-2 text-xs text-slate-600">Ask a question in AI Assistant to display retrieved graph claims here.</p><button onClick={() => setActiveTab("chat")} className="mt-5 text-xs text-indigo-300">Open AI Assistant →</button></div>}
            </div>
          </div>
        )}

        <input ref={fileRef} type="file" accept=".pdf,.docx,.txt" className="hidden" onChange={(e) => uploadFile(e.target.files?.[0])}/>
      </section>
    </main>
  );
}
