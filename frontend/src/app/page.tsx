"use client";

import { FormEvent, useState } from "react";

import {
  ApiError,
  createProduct,
  createWorkspace,
  decideApproval,
  decideContentApproval,
  decideResearchApproval,
  decideSeoApproval,
  generateContent,
  generateResearch,
  generateStrategyBrief,
  generateSeoStrategy,
  listContentBriefs,
  listContentDrafts,
  listResearchArtifacts,
  listSeoStrategies,
  listTasks,
  requestContentApproval,
  requestResearchApproval,
  requestSeoApproval,
  requestStrategyApproval,
  upsertBrandProfile,
  type ApprovalRequest,
  type BrandProfile,
  type ContentBrief,
  type ContentDraft,
  type Product,
  type ResearchArtifact,
  type ResearchType,
  type SeoStrategy,
  type StrategyBrief,
  type Task,
  type Workspace,
} from "@/lib/api";

type Notice = { tone: "error" | "success"; message: string } | null;

function errorMessage(error: unknown): string {
  return error instanceof ApiError
    ? error.message
    : "The request could not be completed. Confirm that the local API is running and try again.";
}

export default function Home() {
  const [workspace, setWorkspace] = useState<Workspace | null>(null);
  const [product, setProduct] = useState<Product | null>(null);
  const [brandProfile, setBrandProfile] = useState<BrandProfile | null>(null);
  const [brief, setBrief] = useState<StrategyBrief | null>(null);
  const [approval, setApproval] = useState<ApprovalRequest | null>(null);
  const [seoStrategies, setSeoStrategies] = useState<SeoStrategy[]>([]);
  const [seoApproval, setSeoApproval] = useState<ApprovalRequest | null>(null);
  const [seoError, setSeoError] = useState<string | null>(null);
  const [contentBriefs, setContentBriefs] = useState<ContentBrief[]>([]);
  const [contentDrafts, setContentDrafts] = useState<ContentDraft[]>([]);
  const [contentApproval, setContentApproval] = useState<ApprovalRequest | null>(null);
  const [contentError, setContentError] = useState<string | null>(null);
  const [contentLoading, setContentLoading] = useState(false);
  const [researchArtifacts, setResearchArtifacts] = useState<ResearchArtifact[]>([]);
  const [researchApproval, setResearchApproval] = useState<ApprovalRequest | null>(null);
  const [researchError, setResearchError] = useState<string | null>(null);
  const [researchLoading, setResearchLoading] = useState(false);
  const [tasks, setTasks] = useState<Task[]>([]);
  const [taskError, setTaskError] = useState<string | null>(null);
  const [workspaceName, setWorkspaceName] = useState("");
  const [productName, setProductName] = useState("");
  const [description, setDescription] = useState("");
  const [audience, setAudience] = useState("");
  const [websiteUrl, setWebsiteUrl] = useState("");
  const [brandName, setBrandName] = useState("");
  const [positioning, setPositioning] = useState("");
  const [voice, setVoice] = useState("");
  const [contentObjective, setContentObjective] = useState("");
  const [contentTopic, setContentTopic] = useState("");
  const [contentAudience, setContentAudience] = useState("");
  const [contentKeyword, setContentKeyword] = useState("");
  const [contentIntent, setContentIntent] = useState("informational");
  const [contentCta, setContentCta] = useState("");
  const [contentInstructions, setContentInstructions] = useState("");
  const [researchType, setResearchType] = useState<ResearchType>("market");
  const [researchObjective, setResearchObjective] = useState("");
  const [researchQuestions, setResearchQuestions] = useState("");
  const [researchScope, setResearchScope] = useState("");
  const [researchGeography, setResearchGeography] = useState("");
  const [researchCompetitors, setResearchCompetitors] = useState("");
  const [researchAudienceFocus, setResearchAudienceFocus] = useState("");
  const [researchConstraints, setResearchConstraints] = useState("");
  const [notice, setNotice] = useState<Notice>(null);
  const [busy, setBusy] = useState(false);

  async function handleWorkspaceSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true);
    setNotice(null);
    try {
      const createdWorkspace = await createWorkspace({ name: workspaceName });
      setWorkspace(createdWorkspace);
      setProduct(null);
      setBrandProfile(null);
      setBrief(null);
      setApproval(null);
      setSeoStrategies([]);
      setSeoApproval(null);
      setSeoError(null);
      setContentBriefs([]);
      setContentDrafts([]);
      setContentApproval(null);
      setContentError(null);
      setResearchArtifacts([]);
      setResearchApproval(null);
      setResearchError(null);
      setNotice({ tone: "success", message: "Workspace created. Add a product to continue." });
    } catch (error) {
      setNotice({ tone: "error", message: errorMessage(error) });
    } finally {
      setBusy(false);
    }
  }

  async function handleProductSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!workspace) return;
    setBusy(true);
    setNotice(null);
    try {
      const createdProduct = await createProduct(workspace.id, {
        name: productName,
        description,
        target_audience: audience || undefined,
        website_url: websiteUrl || undefined,
      });
      setProduct(createdProduct);
      setBrandProfile(null);
      setBrief(null);
      setApproval(null);
      setSeoStrategies([]);
      setSeoApproval(null);
      setSeoError(null);
      setContentBriefs([]);
      setContentDrafts([]);
      setContentApproval(null);
      setContentError(null);
      setResearchArtifacts([]);
      setResearchApproval(null);
      setResearchError(null);
      setNotice({ tone: "success", message: "Product draft saved. You can request a strategy draft." });
    } catch (error) {
      setNotice({ tone: "error", message: errorMessage(error) });
    } finally {
      setBusy(false);
    }
  }

  async function handleBrandProfileSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!workspace || !product) return;
    setBusy(true);
    setNotice(null);
    try {
      const savedProfile = await upsertBrandProfile(workspace.id, product.id, {
        brand_name: brandName,
        positioning,
        voice,
      });
      setBrandProfile(savedProfile);
      setNotice({ tone: "success", message: "Brand profile saved for this product draft." });
    } catch (error) {
      setNotice({ tone: "error", message: errorMessage(error) });
    } finally {
      setBusy(false);
    }
  }

  async function handleStrategyGeneration() {
    if (!workspace || !product) return;
    setBusy(true);
    setNotice(null);
    try {
      const generatedBrief = await generateStrategyBrief(workspace.id, product.id);
      setBrief(generatedBrief);
      setApproval(null);
      setNotice({ tone: "success", message: "Typed strategy draft generated for review." });
    } catch (error) {
      setNotice({ tone: "error", message: errorMessage(error) });
    } finally {
      void refreshTasks();
      setBusy(false);
    }
  }

  async function refreshTasks() {
    if (!workspace) return;
    try {
      setTaskError(null);
      setTasks(await listTasks(workspace.id));
    } catch (error) {
      setTaskError(errorMessage(error));
    }
  }

  async function refreshSeoStrategies() {
    if (!workspace || !product) return;
    try {
      setSeoError(null);
      setSeoStrategies(await listSeoStrategies(workspace.id, product.id));
    } catch (error) {
      setSeoError(errorMessage(error));
    }
  }

  async function handleSeoGeneration() {
    if (!workspace || !product) return;
    setBusy(true);
    setNotice(null);
    setSeoError(null);
    try {
      const generatedStrategy = await generateSeoStrategy(workspace.id, product.id);
      setSeoStrategies((current) => [generatedStrategy, ...current]);
      setSeoApproval(null);
      setNotice({ tone: "success", message: "Typed SEO strategy draft generated for review." });
    } catch (error) {
      setSeoError(errorMessage(error));
    } finally {
      void refreshTasks();
      setBusy(false);
    }
  }

  async function handleSeoApprovalRequest() {
    const seoStrategy = seoStrategies[0];
    if (!workspace || !seoStrategy) return;
    setBusy(true);
    setNotice(null);
    try {
      const requestedApproval = await requestSeoApproval(workspace.id, seoStrategy.id);
      setSeoApproval(requestedApproval);
      setNotice({ tone: "success", message: "SEO strategy review is awaiting a decision." });
    } catch (error) {
      setSeoError(errorMessage(error));
    } finally {
      setBusy(false);
    }
  }

  async function handleSeoDecision(decision: "approved" | "rejected") {
    const seoStrategy = seoStrategies[0];
    if (!workspace || !seoStrategy || !seoApproval) return;
    setBusy(true);
    setNotice(null);
    try {
      const decidedApproval = await decideSeoApproval(
        workspace.id,
        seoStrategy.id,
        seoApproval.id,
        decision,
      );
      setSeoApproval(decidedApproval);
      setSeoStrategies((current) =>
        current.map((item) => (item.id === seoStrategy.id ? { ...item, status: decision } : item)),
      );
      setNotice({ tone: "success", message: `SEO strategy marked ${decision} for internal review.` });
    } catch (error) {
      setSeoError(errorMessage(error));
    } finally {
      setBusy(false);
    }
  }

  async function refreshContent() {
    if (!workspace || !product) return;
    setContentLoading(true);
    try {
      setContentError(null);
      const [loadedBriefs, loadedDrafts] = await Promise.all([
        listContentBriefs(workspace.id, product.id),
        listContentDrafts(workspace.id, product.id),
      ]);
      setContentBriefs(loadedBriefs);
      setContentDrafts(loadedDrafts);
    } catch (error) {
      setContentError(errorMessage(error));
    } finally {
      setContentLoading(false);
    }
  }

  async function handleContentGeneration(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!workspace || !product) return;
    setBusy(true);
    setContentLoading(true);
    setContentError(null);
    setNotice(null);
    try {
      const generated = await generateContent(workspace.id, product.id, {
        content_type: "article",
        objective: contentObjective,
        topic: contentTopic,
        target_audience: contentAudience || undefined,
        target_keyword: contentKeyword || undefined,
        search_intent: contentIntent || undefined,
        desired_call_to_action: contentCta || undefined,
        instructions: contentInstructions || undefined,
      });
      setContentBriefs((current) => [generated.brief, ...current]);
      setContentDrafts((current) => [generated.draft, ...current]);
      setContentApproval(null);
      setNotice({ tone: "success", message: "Typed content brief and draft generated for internal review." });
    } catch (error) {
      setContentError(errorMessage(error));
    } finally {
      void refreshTasks();
      setContentLoading(false);
      setBusy(false);
    }
  }

  async function handleContentApprovalRequest() {
    const contentDraft = contentDrafts[0];
    if (!workspace || !product || !contentDraft) return;
    setBusy(true);
    setContentError(null);
    try {
      const requestedApproval = await requestContentApproval(workspace.id, product.id, contentDraft.id);
      setContentApproval(requestedApproval);
      setNotice({ tone: "success", message: "Content draft is awaiting an authorized review decision." });
    } catch (error) {
      setContentError(errorMessage(error));
    } finally {
      setBusy(false);
    }
  }

  async function handleContentDecision(decision: "approved" | "rejected") {
    const contentDraft = contentDrafts[0];
    if (!workspace || !product || !contentDraft || !contentApproval) return;
    setBusy(true);
    setContentError(null);
    try {
      const decidedApproval = await decideContentApproval(
        workspace.id,
        product.id,
        contentDraft.id,
        contentApproval.id,
        decision,
      );
      setContentApproval(decidedApproval);
      setContentDrafts((current) =>
        current.map((item) => (item.id === contentDraft.id ? { ...item, status: decision } : item)),
      );
      setNotice({
        tone: "success",
        message: `Content draft marked ${decision}. This does not publish or send it anywhere.`,
      });
    } catch (error) {
      setContentError(errorMessage(error));
    } finally {
      setBusy(false);
    }
  }

  async function refreshResearch() {
    if (!workspace || !product) return;
    setResearchLoading(true);
    try {
      setResearchError(null);
      setResearchArtifacts(await listResearchArtifacts(workspace.id, product.id));
    } catch (error) {
      setResearchError(errorMessage(error));
    } finally {
      setResearchLoading(false);
    }
  }

  async function handleResearchGeneration(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!workspace || !product) return;
    setBusy(true);
    setResearchLoading(true);
    setResearchError(null);
    setNotice(null);
    try {
      const generated = await generateResearch(workspace.id, product.id, {
        research_type: researchType,
        objective: researchObjective,
        questions: researchQuestions.split("\n").map((item) => item.trim()).filter(Boolean),
        scope: researchScope || undefined,
        geography: researchGeography || undefined,
        competitor_targets: researchCompetitors.split(",").map((item) => item.trim()).filter(Boolean),
        audience_focus: researchAudienceFocus || undefined,
        constraints: researchConstraints || undefined,
      });
      setResearchArtifacts((current) => [generated.artifact, ...current]);
      setResearchApproval(null);
      setNotice({ tone: "success", message: "Source-aware research artifact generated for internal review." });
    } catch (error) {
      setResearchError(errorMessage(error));
    } finally {
      void refreshTasks();
      setResearchLoading(false);
      setBusy(false);
    }
  }

  async function handleResearchApprovalRequest() {
    const artifact = researchArtifacts[0];
    if (!workspace || !product || !artifact) return;
    setBusy(true);
    setResearchError(null);
    try {
      const requestedApproval = await requestResearchApproval(workspace.id, product.id, artifact.id);
      setResearchApproval(requestedApproval);
      setNotice({ tone: "success", message: "Research artifact is awaiting an authorized review decision." });
    } catch (error) {
      setResearchError(errorMessage(error));
    } finally {
      setBusy(false);
    }
  }

  async function handleResearchDecision(decision: "approved" | "rejected") {
    const artifact = researchArtifacts[0];
    if (!workspace || !product || !artifact || !researchApproval) return;
    setBusy(true);
    setResearchError(null);
    try {
      const decidedApproval = await decideResearchApproval(
        workspace.id,
        product.id,
        artifact.id,
        researchApproval.id,
        decision,
      );
      setResearchApproval(decidedApproval);
      setResearchArtifacts((current) =>
        current.map((item) => (item.id === artifact.id ? { ...item, status: decision } : item)),
      );
      setNotice({
        tone: "success",
        message: `Research artifact marked ${decision}. This accepts it internally; it does not independently verify every claim.`,
      });
    } catch (error) {
      setResearchError(errorMessage(error));
    } finally {
      setBusy(false);
    }
  }

  async function handleApprovalRequest() {
    if (!workspace || !brief) return;
    setBusy(true);
    setNotice(null);
    try {
      const requestedApproval = await requestStrategyApproval(workspace.id, brief.id);
      setApproval(requestedApproval);
      setNotice({ tone: "success", message: "Local review record is awaiting a decision." });
    } catch (error) {
      setNotice({ tone: "error", message: errorMessage(error) });
    } finally {
      setBusy(false);
    }
  }

  async function handleDecision(decision: "approved" | "rejected") {
    if (!workspace || !brief || !approval) return;
    setBusy(true);
    setNotice(null);
    try {
      const decidedApproval = await decideApproval(workspace.id, brief.id, approval.id, decision);
      setApproval(decidedApproval);
      setBrief({ ...brief, status: decision });
      setNotice({
        tone: "success",
        message: `Local strategy record marked ${decision}. This does not authorize an external action.`,
      });
    } catch (error) {
      setNotice({ tone: "error", message: errorMessage(error) });
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="min-h-screen bg-slate-950 px-5 py-10 text-slate-100 sm:px-8 lg:px-12">
      <div className="mx-auto max-w-6xl">
        <header className="mb-10 flex flex-col gap-4 border-b border-slate-800 pb-8 md:flex-row md:items-end md:justify-between">
          <div>
            <p className="mb-2 text-sm font-semibold uppercase tracking-[0.24em] text-cyan-300">
              Digital Growth OS
            </p>
            <h1 className="text-3xl font-semibold tracking-tight text-white sm:text-4xl">
              Product strategy review
            </h1>
            <p className="mt-3 max-w-2xl text-slate-400">
              A workspace-scoped draft workflow. Strategy generation uses only a configured backend
              provider; it never substitutes invented results in the interface.
            </p>
          </div>
          <span className="w-fit rounded-full border border-amber-400/30 bg-amber-400/10 px-3 py-1 text-sm text-amber-200">
            Local foundation — no external actions
          </span>
        </header>

        {notice ? (
          <div
            className={`mb-6 rounded-xl border px-4 py-3 text-sm ${
              notice.tone === "error"
                ? "border-rose-400/30 bg-rose-400/10 text-rose-100"
                : "border-emerald-400/30 bg-emerald-400/10 text-emerald-100"
            }`}
            role="status"
          >
            {notice.message}
          </div>
        ) : null}

        <section className="grid gap-6 lg:grid-cols-2">
          <form className="card" onSubmit={handleWorkspaceSubmit}>
            <p className="eyebrow">01 — Workspace</p>
            <h2 className="mt-1 text-xl font-semibold">Create an isolated workspace</h2>
            <label className="label" htmlFor="workspace-name">
              Workspace name
              <input
                className="field"
                id="workspace-name"
                minLength={2}
                onChange={(event) => setWorkspaceName(event.target.value)}
                required
                value={workspaceName}
              />
            </label>
            <button className="button-primary mt-5" disabled={busy} type="submit">
              Create workspace
            </button>
            {workspace ? <p className="mt-4 text-sm text-emerald-200">Active: {workspace.name}</p> : null}
          </form>

          <form className="card" onSubmit={handleProductSubmit}>
            <p className="eyebrow">02 — Product</p>
            <h2 className="mt-1 text-xl font-semibold">Capture product context</h2>
            <fieldset className="mt-5 space-y-4" disabled={!workspace || busy}>
              <label className="label" htmlFor="product-name">
                Product name
                <input
                  className="field"
                  id="product-name"
                  minLength={2}
                  onChange={(event) => setProductName(event.target.value)}
                  required
                  value={productName}
                />
              </label>
              <label className="label" htmlFor="product-description">
                Product description
                <textarea
                  className="field min-h-24"
                  id="product-description"
                  minLength={10}
                  onChange={(event) => setDescription(event.target.value)}
                  required
                  value={description}
                />
              </label>
              <label className="label" htmlFor="target-audience">
                Target audience (optional)
                <input className="field" id="target-audience" onChange={(event) => setAudience(event.target.value)} value={audience} />
              </label>
              <label className="label" htmlFor="website-url">
                Website URL (optional)
                <input className="field" id="website-url" onChange={(event) => setWebsiteUrl(event.target.value)} type="url" value={websiteUrl} />
              </label>
            </fieldset>
            <button className="button-primary mt-5" disabled={!workspace || busy} type="submit">
              Save product draft
            </button>
          </form>
        </section>

        <form className="card mt-6" onSubmit={handleBrandProfileSubmit}>
          <p className="eyebrow">03 — Brand</p>
          <h2 className="mt-1 text-xl font-semibold">Record brand direction</h2>
          <p className="mt-1 text-sm text-slate-400">
            Saved only within the active product and workspace. It does not publish or authorize external work.
          </p>
          <fieldset className="mt-5 grid gap-4" disabled={!product || busy}>
            <label className="label" htmlFor="brand-name">
              Brand name
              <input
                className="field"
                id="brand-name"
                minLength={2}
                onChange={(event) => setBrandName(event.target.value)}
                required
                value={brandName}
              />
            </label>
            <label className="label" htmlFor="brand-positioning">
              Positioning
              <textarea
                className="field min-h-24"
                id="brand-positioning"
                minLength={10}
                onChange={(event) => setPositioning(event.target.value)}
                required
                value={positioning}
              />
            </label>
            <label className="label" htmlFor="brand-voice">
              Voice
              <input
                className="field"
                id="brand-voice"
                minLength={2}
                onChange={(event) => setVoice(event.target.value)}
                required
                value={voice}
              />
            </label>
          </fieldset>
          <button className="button-primary mt-5" disabled={!product || busy} type="submit">
            Save brand profile
          </button>
          {brandProfile ? (
            <dl className="mt-5 grid gap-3 rounded-xl border border-slate-700 bg-slate-950/70 p-4 text-sm">
              <div><dt className="muted-label">Saved brand</dt><dd>{brandProfile.brand_name}</dd></div>
              <div><dt className="muted-label">Positioning</dt><dd>{brandProfile.positioning}</dd></div>
              <div><dt className="muted-label">Voice</dt><dd>{brandProfile.voice}</dd></div>
            </dl>
          ) : null}
        </form>

      <section className="card mt-6">
          <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
            <div>
              <p className="eyebrow">04 — Strategy</p>
              <h2 className="mt-1 text-xl font-semibold">Generate and review a typed draft</h2>
              <p className="mt-1 text-sm text-slate-400">
                The button returns an explicit unavailable state until a real backend provider is configured.
              </p>
            </div>
            <button className="button-primary" disabled={!product || busy} onClick={handleStrategyGeneration} type="button">
              Generate strategy draft
            </button>
          </div>

          {brief ? (
            <article className="mt-6 rounded-xl border border-slate-700 bg-slate-950/70 p-5">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <h3 className="text-lg font-semibold">Strategy draft</h3>
                <span className="rounded-full bg-slate-800 px-3 py-1 text-sm capitalize text-slate-200">{brief.status}</span>
              </div>
              <p className="mt-4 text-slate-300">{brief.content.executive_summary}</p>
              <dl className="mt-5 grid gap-4 text-sm sm:grid-cols-2">
                <div><dt className="muted-label">Primary audience</dt><dd>{brief.content.primary_audience}</dd></div>
                <div><dt className="muted-label">Provider</dt><dd>{brief.provider_name}</dd></div>
                <div><dt className="muted-label">Channels</dt><dd>{brief.content.recommended_channels.join(", ")}</dd></div>
                <div><dt className="muted-label">Message pillars</dt><dd>{brief.content.message_pillars.join(", ")}</dd></div>
              </dl>
              <p className="mt-5 text-sm text-slate-400">{brief.content.execution_notes}</p>
              {!approval ? (
                <button className="button-secondary mt-6" disabled={busy} onClick={handleApprovalRequest} type="button">Request local review record</button>
              ) : approval.status === "pending" ? (
                <div className="mt-6 rounded-lg border border-amber-400/25 bg-amber-400/10 p-4">
                  <p className="text-sm text-amber-100">A signed workspace session and an owner or admin decision are required. This record never authorizes external work.</p>
                  <div className="mt-3 flex flex-wrap gap-3">
                    <button className="button-primary" disabled={busy} onClick={() => handleDecision("approved")} type="button">Mark locally approved</button>
                    <button className="button-secondary" disabled={busy} onClick={() => handleDecision("rejected")} type="button">Mark rejected</button>
                  </div>
                </div>
              ) : <p className="mt-6 text-sm text-slate-300">Local review record: {approval.status}</p>}
            </article>
          ) : null}
        </section>

        <section className="card mt-6" aria-busy={researchLoading} aria-labelledby="research-heading">
          <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
            <div>
              <p className="eyebrow">05 — Research</p>
              <h2 className="mt-1 text-xl font-semibold" id="research-heading">Create source-aware research</h2>
              <p className="mt-1 text-sm text-slate-400">Research stays product-scoped and reviewable. Without a configured external provider, results are explicitly labeled as AI-derived analysis of existing product context—not verified external research.</p>
            </div>
            <button className="button-secondary" disabled={!product || busy || researchLoading} onClick={() => void refreshResearch()} type="button">
              {researchLoading ? "Loading…" : "Refresh research history"}
            </button>
          </div>
          {researchError ? <p className="mt-4 text-sm text-rose-200" role="status">{researchError}</p> : null}
          {!product ? <p className="mt-4 text-sm text-slate-400">Save a product before requesting research.</p> : null}
          {product && brief?.status !== "approved" ? <p className="mt-4 text-sm text-amber-100">An approved marketing strategy is required before research generation.</p> : null}

          <form className="mt-6 rounded-xl border border-slate-700 bg-slate-950/70 p-5" onSubmit={handleResearchGeneration}>
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <h3 className="text-lg font-semibold">New research request</h3>
                <p className="mt-1 text-sm text-slate-400">Market, competitor, and audience requests share the same evidence and provenance contract.</p>
              </div>
              <span className="rounded-full bg-slate-800 px-3 py-1 text-sm text-slate-200">Internal research</span>
            </div>
            <fieldset className="mt-5 grid gap-4 sm:grid-cols-2" disabled={!product || busy || researchLoading || brief?.status !== "approved"}>
              <label className="label" htmlFor="research-type">
                Research type
                <select className="field" id="research-type" onChange={(event) => setResearchType(event.target.value as ResearchType)} value={researchType}>
                  <option value="market">Market research</option>
                  <option value="competitor">Competitor research</option>
                  <option value="audience">Audience research</option>
                </select>
              </label>
              <label className="label" htmlFor="research-geography">
                Geography (optional)
                <input className="field" id="research-geography" onChange={(event) => setResearchGeography(event.target.value)} value={researchGeography} />
              </label>
              <label className="label sm:col-span-2" htmlFor="research-objective">
                Objective
                <textarea className="field min-h-20" id="research-objective" minLength={10} onChange={(event) => setResearchObjective(event.target.value)} required value={researchObjective} />
              </label>
              <label className="label sm:col-span-2" htmlFor="research-questions">
                Questions (one per line, optional)
                <textarea className="field min-h-20" id="research-questions" onChange={(event) => setResearchQuestions(event.target.value)} value={researchQuestions} />
              </label>
              <label className="label" htmlFor="research-scope">
                Scope (optional)
                <input className="field" id="research-scope" onChange={(event) => setResearchScope(event.target.value)} value={researchScope} />
              </label>
              <label className="label" htmlFor="research-audience-focus">
                Audience focus (optional)
                <input className="field" id="research-audience-focus" onChange={(event) => setResearchAudienceFocus(event.target.value)} value={researchAudienceFocus} />
              </label>
              <label className="label sm:col-span-2" htmlFor="research-competitors">
                Competitor targets (comma-separated, optional)
                <input className="field" id="research-competitors" onChange={(event) => setResearchCompetitors(event.target.value)} value={researchCompetitors} />
              </label>
              <label className="label sm:col-span-2" htmlFor="research-constraints">
                Constraints (optional)
                <input className="field" id="research-constraints" onChange={(event) => setResearchConstraints(event.target.value)} value={researchConstraints} />
              </label>
            </fieldset>
            <button className="button-primary mt-5" disabled={!product || busy || researchLoading || brief?.status !== "approved"} type="submit">
              {researchLoading ? "Generating…" : "Generate research artifact"}
            </button>
          </form>

          {product && !researchError && !researchLoading && researchArtifacts.length === 0 ? <p className="mt-5 text-sm text-slate-400">No research artifacts are available for this product. Generate a scoped request after approving its marketing strategy.</p> : null}
          {researchArtifacts[0] ? (
            <article className="mt-6 rounded-xl border border-slate-700 bg-slate-950/70 p-5">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div>
                  <p className="eyebrow">{researchArtifacts[0].research_type} research — revision {researchArtifacts[0].revision}</p>
                  <h3 className="mt-1 text-xl font-semibold">Research artifact</h3>
                </div>
                <span className="rounded-full bg-slate-800 px-3 py-1 text-sm capitalize text-slate-200">{researchArtifacts[0].status}</span>
              </div>
              <p className="mt-4 text-slate-300">{researchArtifacts[0].executive_summary}</p>
              <dl className="mt-5 grid gap-4 text-sm sm:grid-cols-2">
                <div><dt className="muted-label">Evidence mode</dt><dd>{researchArtifacts[0].generation_metadata.evidence_mode.replaceAll("_", " ")}</dd></div>
                <div><dt className="muted-label">Provider</dt><dd>{researchArtifacts[0].provider_name}</dd></div>
                <div><dt className="muted-label">Claims</dt><dd>{researchArtifacts[0].generation_metadata.claim_count}</dd></div>
                <div><dt className="muted-label">Sources</dt><dd>{researchArtifacts[0].generation_metadata.source_count} ({researchArtifacts[0].generation_metadata.external_source_count} external)</dd></div>
              </dl>
              <div className="mt-5 grid gap-5 lg:grid-cols-2">
                <div>
                  <p className="muted-label">Findings</p>
                  <ul className="mt-2 space-y-3 text-sm text-slate-300">{researchArtifacts[0].findings.map((finding) => <li className="rounded-lg border border-slate-800 p-3" key={finding.heading}><p className="font-medium text-slate-100">{finding.heading}</p><p className="mt-1">{finding.summary}</p></li>)}</ul>
                </div>
                <div>
                  <p className="muted-label">Research gaps and unknowns</p>
                  <ul className="mt-2 list-disc space-y-1 pl-5 text-sm text-slate-300">{[...researchArtifacts[0].research_gaps, ...researchArtifacts[0].unknowns].length ? [...researchArtifacts[0].research_gaps, ...researchArtifacts[0].unknowns].map((item) => <li key={item}>{item}</li>) : <li>No gaps or unknowns were recorded.</li>}</ul>
                </div>
              </div>
              <div className="mt-5 grid gap-5 lg:grid-cols-2">
                <div>
                  <p className="muted-label">Claims and provenance</p>
                  <ul className="mt-2 space-y-3 text-sm text-slate-300">{researchArtifacts[0].claims.map((claim) => <li className="rounded-lg border border-slate-800 p-3" key={claim.id}><p>{claim.statement}</p><p className="mt-2 text-xs text-slate-400">{claim.provenance_type.replaceAll("_", " ")} · {claim.confidence} confidence</p>{claim.evidence_note ? <p className="mt-1 text-xs text-slate-400">{claim.evidence_note}</p> : null}<p className="mt-2 text-xs text-slate-400">Evidence: {claim.source_ids.length ? claim.source_ids.map((sourceId) => { const source = researchArtifacts[0].sources.find((item) => item.id === sourceId); return source ? <span key={sourceId}>{source.title}{" "}</span> : null; }) : "No linked evidence"}</p></li>)}</ul>
                </div>
                <div>
                  <p className="muted-label">Sources</p>
                  <ul className="mt-2 space-y-3 text-sm text-slate-300">{researchArtifacts[0].sources.map((source) => <li className="rounded-lg border border-slate-800 p-3" key={source.id}><p className="font-medium text-slate-100">{source.source_url ? <a className="text-cyan-200 underline" href={source.source_url} rel="noreferrer" target="_blank">{source.title}</a> : source.title}</p><p className="mt-1 text-xs text-slate-400">{source.source_type.replaceAll("_", " ")}{source.publisher ? ` · ${source.publisher}` : ""}{source.retrieved_at ? ` · retrieved ${new Date(source.retrieved_at).toLocaleDateString()}` : ""}</p>{source.evidence_notes ? <p className="mt-1 text-xs text-slate-400">{source.evidence_notes}</p> : null}</li>)}</ul>
                </div>
              </div>
              <div className="mt-5 grid gap-4 text-sm sm:grid-cols-2"><div><p className="muted-label">Opportunities</p><ul className="mt-1 list-disc space-y-1 pl-5 text-slate-300">{researchArtifacts[0].opportunities.map((item) => <li key={item}>{item}</li>)}</ul></div><div><p className="muted-label">Recommended next actions</p><ul className="mt-1 list-disc space-y-1 pl-5 text-slate-300">{researchArtifacts[0].recommended_next_actions.map((item) => <li key={item}>{item}</li>)}</ul></div></div>
              {!researchApproval ? <button className="button-secondary mt-6" disabled={busy} onClick={handleResearchApprovalRequest} type="button">Request research review</button> : researchApproval.status === "pending" ? (
                <div className="mt-6 rounded-lg border border-amber-400/25 bg-amber-400/10 p-4"><p className="text-sm text-amber-100">A different workspace owner or admin must decide. Approval accepts this artifact for internal use; it does not verify every claim or trigger an external action.</p><div className="mt-3 flex flex-wrap gap-3"><button className="button-primary" disabled={busy} onClick={() => handleResearchDecision("approved")} type="button">Approve research artifact</button><button className="button-secondary" disabled={busy} onClick={() => handleResearchDecision("rejected")} type="button">Reject research artifact</button></div></div>
              ) : <p className="mt-6 text-sm text-slate-300">Research review record: {researchApproval.status}</p>}
            </article>
          ) : null}
        </section>

        <section className="card mt-6" aria-busy={busy} aria-labelledby="seo-strategy-heading">
          <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
            <div>
              <p className="eyebrow">06 — SEO strategy</p>
              <h2 className="mt-1 text-xl font-semibold" id="seo-strategy-heading">Generate an evidence-limited draft</h2>
              <p className="mt-1 text-sm text-slate-400">Requires an approved marketing strategy. This draft contains no invented search metrics and never changes a website.</p>
            </div>
            <div className="flex flex-wrap gap-3">
              <button className="button-secondary" disabled={!product || busy} onClick={() => void refreshSeoStrategies()} type="button">{busy ? "Working…" : "Refresh SEO strategies"}</button>
              <button className="button-primary" disabled={!product || busy} onClick={handleSeoGeneration} type="button">{busy ? "Generating…" : "Generate SEO strategy"}</button>
            </div>
          </div>
          {seoError ? <p className="mt-4 text-sm text-rose-200" role="status">{seoError}</p> : null}
          {!product ? <p className="mt-4 text-sm text-slate-400">Save a product before viewing or generating its SEO strategies.</p> : null}
          {product && !seoError && seoStrategies.length === 0 ? <p className="mt-4 text-sm text-slate-400">No SEO strategies are loaded for this product. Generate one after an authorized marketing strategy is approved.</p> : null}
          {seoStrategies[0] ? (
            <article className="mt-6 rounded-xl border border-slate-700 bg-slate-950/70 p-5">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <h3 className="text-lg font-semibold">SEO strategy — revision {seoStrategies[0].revision}</h3>
                <span className="rounded-full bg-slate-800 px-3 py-1 text-sm capitalize text-slate-200">{seoStrategies[0].status}</span>
              </div>
              <p className="mt-4 text-slate-300">{seoStrategies[0].content.seo_objective}</p>
              <dl className="mt-5 grid gap-4 text-sm sm:grid-cols-2">
                <div><dt className="muted-label">Search positioning</dt><dd>{seoStrategies[0].content.search_positioning}</dd></div>
                <div><dt className="muted-label">Provider</dt><dd>{seoStrategies[0].provider_name}</dd></div>
                <div><dt className="muted-label">Audience</dt><dd>{seoStrategies[0].content.target_search_audiences.join(", ")}</dd></div>
                <div><dt className="muted-label">Intent</dt><dd>{seoStrategies[0].content.search_intent_categories.join(", ")}</dd></div>
                <div><dt className="muted-label">Seed topics</dt><dd>{seoStrategies[0].content.seed_topics.join(", ")}</dd></div>
                <div><dt className="muted-label">Keyword themes</dt><dd>{seoStrategies[0].content.keyword_themes.join(", ")}</dd></div>
              </dl>
              <div className="mt-5 grid gap-4 text-sm sm:grid-cols-2">
                <div><p className="muted-label">Priority opportunities</p><ul className="mt-1 list-disc space-y-1 pl-5 text-slate-300">{seoStrategies[0].content.priority_opportunities.map((item) => <li key={item}>{item}</li>)}</ul></div>
                <div><p className="muted-label">Next actions</p><ul className="mt-1 list-disc space-y-1 pl-5 text-slate-300">{seoStrategies[0].content.next_actions.map((item) => <li key={item}>{item}</li>)}</ul></div>
              </div>
              <p className="mt-5 text-sm text-slate-400">Assumptions: {seoStrategies[0].content.assumptions.join(" ")}</p>
              {!seoApproval ? <button className="button-secondary mt-6" disabled={busy} onClick={handleSeoApprovalRequest} type="button">{busy ? "Requesting review…" : "Request SEO review"}</button> : seoApproval.status === "pending" ? (
                <div className="mt-6 rounded-lg border border-amber-400/25 bg-amber-400/10 p-4">
                  <p className="text-sm text-amber-100">Only a different workspace owner or admin can make this server-enforced decision. Approval does not trigger publishing, crawling, or spend.</p>
                  <div className="mt-3 flex flex-wrap gap-3">
                    <button className="button-primary" disabled={busy} onClick={() => handleSeoDecision("approved")} type="button">Approve SEO strategy</button>
                    <button className="button-secondary" disabled={busy} onClick={() => handleSeoDecision("rejected")} type="button">Reject SEO strategy</button>
                  </div>
                </div>
              ) : <p className="mt-6 text-sm text-slate-300">SEO review record: {seoApproval.status}</p>}
            </article>
          ) : null}
        </section>

        <section className="card mt-6" aria-busy={contentLoading} aria-labelledby="content-heading">
          <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
            <div>
              <p className="eyebrow">07 — Content</p>
              <h2 className="mt-1 text-xl font-semibold" id="content-heading">Create a reviewable article draft</h2>
              <p className="mt-1 text-sm text-slate-400">Uses this product’s approved strategy and SEO plan. Content stays internal until an authorized human review decision; publishing is not available here.</p>
            </div>
            <button className="button-secondary" disabled={!product || busy || contentLoading} onClick={() => void refreshContent()} type="button">
              {contentLoading ? "Loading…" : "Refresh content history"}
            </button>
          </div>

          {contentError ? <p className="mt-4 text-sm text-rose-200" role="status">{contentError}</p> : null}
          {!product ? <p className="mt-4 text-sm text-slate-400">Save a product before requesting content.</p> : null}
          {product && seoStrategies[0]?.status !== "approved" ? <p className="mt-4 text-sm text-amber-100">An approved SEO strategy is required before content generation.</p> : null}

          <form className="mt-6 rounded-xl border border-slate-700 bg-slate-950/70 p-5" onSubmit={handleContentGeneration}>
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <h3 className="text-lg font-semibold">New article request</h3>
                <p className="mt-1 text-sm text-slate-400">The first Content Agent workflow produces a typed brief and long-form article draft.</p>
              </div>
              <span className="rounded-full bg-slate-800 px-3 py-1 text-sm text-slate-200">Article</span>
            </div>
            <fieldset className="mt-5 grid gap-4 sm:grid-cols-2" disabled={!product || busy || contentLoading || seoStrategies[0]?.status !== "approved"}>
              <label className="label sm:col-span-2" htmlFor="content-objective">
                Objective
                <textarea className="field min-h-20" id="content-objective" minLength={10} onChange={(event) => setContentObjective(event.target.value)} required value={contentObjective} />
              </label>
              <label className="label" htmlFor="content-topic">
                Topic
                <input className="field" id="content-topic" minLength={3} onChange={(event) => setContentTopic(event.target.value)} required value={contentTopic} />
              </label>
              <label className="label" htmlFor="content-audience">
                Target audience
                <input className="field" id="content-audience" onChange={(event) => setContentAudience(event.target.value)} value={contentAudience} />
              </label>
              <label className="label" htmlFor="content-keyword">
                Target keyword or topic cluster
                <input className="field" id="content-keyword" onChange={(event) => setContentKeyword(event.target.value)} value={contentKeyword} />
              </label>
              <label className="label" htmlFor="content-intent">
                Search intent
                <select className="field" id="content-intent" onChange={(event) => setContentIntent(event.target.value)} value={contentIntent}>
                  <option value="informational">Informational</option>
                  <option value="commercial investigation">Commercial investigation</option>
                  <option value="navigational">Navigational</option>
                </select>
              </label>
              <label className="label" htmlFor="content-cta">
                Desired call-to-action
                <input className="field" id="content-cta" onChange={(event) => setContentCta(event.target.value)} value={contentCta} />
              </label>
              <label className="label" htmlFor="content-instructions">
                Optional instructions
                <input className="field" id="content-instructions" onChange={(event) => setContentInstructions(event.target.value)} value={contentInstructions} />
              </label>
            </fieldset>
            <button className="button-primary mt-5" disabled={!product || busy || contentLoading || seoStrategies[0]?.status !== "approved"} type="submit">
              {contentLoading ? "Generating…" : "Generate content brief and draft"}
            </button>
          </form>

          {product && !contentError && !contentLoading && contentDrafts.length === 0 ? <p className="mt-5 text-sm text-slate-400">No content drafts are available for this product. Generate a first internal draft after approving its SEO strategy.</p> : null}
          {contentBriefs[0] && contentDrafts[0] ? (
            <article className="mt-6 rounded-xl border border-slate-700 bg-slate-950/70 p-5">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div>
                  <p className="eyebrow">Brief and draft — revision {contentDrafts[0].revision}</p>
                  <h3 className="mt-1 text-xl font-semibold">{contentDrafts[0].title}</h3>
                </div>
                <span className="rounded-full bg-slate-800 px-3 py-1 text-sm capitalize text-slate-200">{contentDrafts[0].status}</span>
              </div>
              <dl className="mt-5 grid gap-4 text-sm sm:grid-cols-2">
                <div><dt className="muted-label">Content objective</dt><dd>{contentBriefs[0].content.content_objective}</dd></div>
                <div><dt className="muted-label">Primary topic</dt><dd>{contentBriefs[0].content.primary_topic}</dd></div>
                <div><dt className="muted-label">Audience</dt><dd>{contentBriefs[0].content.target_audience}</dd></div>
                <div><dt className="muted-label">SEO relationship</dt><dd>Strategy {contentDrafts[0].source_seo_strategy_id.slice(0, 8)}</dd></div>
              </dl>
              <div className="mt-5 grid gap-4 text-sm lg:grid-cols-2">
                <div><p className="muted-label">Brief outline</p><ul className="mt-2 list-disc space-y-1 pl-5 text-slate-300">{contentBriefs[0].content.outline.map((section) => <li key={section.heading}><span className="font-medium text-slate-100">{section.heading}:</span> {section.purpose}</li>)}</ul></div>
                <div><p className="muted-label">Factual gaps for review</p><ul className="mt-2 list-disc space-y-1 pl-5 text-slate-300">{contentBriefs[0].content.factual_gaps.length ? contentBriefs[0].content.factual_gaps.map((gap) => <li key={gap}>{gap}</li>) : <li>No factual gaps were recorded.</li>}</ul></div>
              </div>
              <p className="mt-5 text-slate-300">{contentDrafts[0].summary}</p>
              <div className="mt-5 space-y-5 rounded-lg border border-slate-800 p-5 text-slate-200">
                {contentDrafts[0].sections.map((section) => <section key={section.heading}><h4 className="text-base font-semibold text-white">{section.heading}</h4><p className="mt-2 whitespace-pre-wrap leading-7">{section.content}</p></section>)}
              </div>
              <p className="mt-5 whitespace-pre-wrap leading-7 text-slate-300">{contentDrafts[0].body}</p>
              <dl className="mt-5 grid gap-3 text-sm sm:grid-cols-2">
                <div><dt className="muted-label">Meta title</dt><dd>{contentDrafts[0].metadata_json.meta_title}</dd></div>
                <div><dt className="muted-label">Suggested slug</dt><dd>{contentDrafts[0].metadata_json.suggested_slug}</dd></div>
              </dl>
              {contentDrafts[0].call_to_action ? <p className="mt-5 text-sm text-cyan-100">Call-to-action: {contentDrafts[0].call_to_action}</p> : null}
              {!contentApproval ? <button className="button-secondary mt-6" disabled={busy} onClick={handleContentApprovalRequest} type="button">Request content review</button> : contentApproval.status === "pending" ? (
                <div className="mt-6 rounded-lg border border-amber-400/25 bg-amber-400/10 p-4">
                  <p className="text-sm text-amber-100">A different workspace owner or admin must decide. Approval preserves this internal draft; it does not publish it.</p>
                  <div className="mt-3 flex flex-wrap gap-3">
                    <button className="button-primary" disabled={busy} onClick={() => handleContentDecision("approved")} type="button">Approve content draft</button>
                    <button className="button-secondary" disabled={busy} onClick={() => handleContentDecision("rejected")} type="button">Reject content draft</button>
                  </div>
                </div>
              ) : <p className="mt-6 text-sm text-slate-300">Content review record: {contentApproval.status}</p>}
            </article>
          ) : null}
        </section>

        <section className="card mt-6" aria-labelledby="task-status-heading">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <p className="eyebrow">08 — Task status</p>
              <h2 className="mt-1 text-xl font-semibold" id="task-status-heading">Workspace task activity</h2>
              <p className="mt-1 text-sm text-slate-400">Shows safe lifecycle metadata only; task inputs and generated content are not exposed here.</p>
            </div>
            <button className="button-secondary" disabled={!workspace || busy} onClick={() => void refreshTasks()} type="button">Refresh task status</button>
          </div>
          {taskError ? <p className="mt-4 text-sm text-rose-200" role="status">{taskError}</p> : null}
          {workspace && !taskError && tasks.length === 0 ? <p className="mt-4 text-sm text-slate-400">No observable tasks have been created in this workspace.</p> : null}
          {tasks.length ? <ul className="mt-4 space-y-3" aria-live="polite">{tasks.map((task) => <li className="rounded-lg border border-slate-700 bg-slate-950/70 p-4" key={task.id}><div className="flex flex-wrap items-center justify-between gap-2"><span className="font-medium text-slate-100">{task.task_type}</span><span className="rounded-full bg-slate-800 px-2 py-1 text-xs capitalize text-slate-200">{task.status}</span></div>{task.error_code ? <p className="mt-2 text-sm text-rose-200">Failure: {task.error_code.replaceAll("_", " ")}</p> : <p className="mt-2 text-sm text-slate-400">Created {new Date(task.created_at).toLocaleString()}</p>}</li>)}</ul> : null}
        </section>
      </div>
    </main>
  );
}
