const apiBaseUrl = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api/v1";

export class ApiError extends Error {
  constructor(message: string, readonly status: number) { super(message); this.name = "ApiError"; }
}

export type Workspace = { id: string; name: string; created_at: string };
export type Product = { id: string; workspace_id: string; name: string; description: string; website_url: string | null; target_audience: string | null; status: string };
export type BrandProfile = { id: string; workspace_id: string; product_id: string; brand_name: string; positioning: string; voice: string };
export type StrategyBrief = { id: string; workspace_id: string; product_id: string; status: string; provider_name: string; content: { executive_summary: string; primary_audience: string; recommended_channels: string[]; message_pillars: string[]; execution_notes: string } };
export type ApprovalRequest = { id: string; status: string };
export type SeoStrategy = { id: string; workspace_id: string; product_id: string; revision: number; status: string; provider_name: string; content: { seo_objective: string; search_positioning: string; target_search_audiences: string[]; seed_topics: string[]; keyword_themes: string[]; search_intent_categories: string[]; priority_opportunities: string[]; recommended_page_types: string[]; content_opportunities: string[]; technical_considerations: string[]; on_page_recommendations: string[]; internal_linking_direction: string; measurement_recommendations: string[]; assumptions: string[]; risks: string[]; next_actions: string[] } };
export type ContentRequestInput = { content_type: "article"; objective: string; topic: string; target_audience?: string; target_keyword?: string; search_intent?: string; desired_call_to_action?: string; instructions?: string };
export type ContentBrief = { id: string; content_request_id: string; source_strategy_brief_id: string; source_seo_strategy_id: string; content: { working_title: string; content_objective: string; target_audience: string; primary_topic: string; seo_search_intent: string | null; keyword_themes: string[]; recommended_angle: string; key_messages: string[]; outline: { heading: string; purpose: string }[]; brand_guidance: string | null; call_to_action: string | null; seo_considerations: string[]; internal_link_opportunities: string[]; assumptions: string[]; factual_gaps: string[] } };
export type ContentDraft = { id: string; product_id: string; content_request_id: string; content_brief_id: string; source_strategy_brief_id: string; source_seo_strategy_id: string; source_task_id: string; revision: number; status: string; title: string; summary: string; body: string; sections: { heading: string; content: string }[]; call_to_action: string | null; metadata_json: { meta_title: string; meta_description: string; suggested_slug: string }; provider_name: string; created_at: string };
export type ContentGeneration = { request: { id: string; status: string }; brief: ContentBrief; draft: ContentDraft };
export type ResearchType = "market" | "competitor" | "audience";
export type ResearchRequestInput = { research_type: ResearchType; objective: string; questions?: string[]; scope?: string; geography?: string; competitor_targets?: string[]; audience_focus?: string; constraints?: string; user_context?: string };
export type ResearchSource = { id: string; source_key: string; source_type: "persisted_product_fact" | "user_provided_fact" | "ai_inference" | "external_source" | "measured_platform_data"; title: string; source_url: string | null; publisher: string | null; retrieved_at: string | null; evidence_notes: string | null };
export type ResearchClaim = { id: string; claim_key: string; statement: string; provenance_type: ResearchSource["source_type"]; confidence: "low" | "medium" | "high"; evidence_note: string | null; source_ids: string[] };
export type ResearchArtifact = { id: string; product_id: string; research_request_id: string; source_strategy_brief_id: string; source_task_id: string; research_type: ResearchType; revision: number; status: string; objective: string; executive_summary: string; findings: { category: string; heading: string; summary: string; claim_keys: string[] }[]; opportunities: string[]; risks: string[]; assumptions: string[]; unknowns: string[]; research_gaps: string[]; recommended_next_actions: string[]; generation_metadata: { claim_count: number; source_count: number; external_source_count: number; evidence_mode: string }; provider_name: string; created_at: string; claims: ResearchClaim[]; sources: ResearchSource[] };
export type ResearchGeneration = { request: { id: string; status: string }; artifact: ResearchArtifact };
export type TaskStatus = "queued" | "running" | "completed" | "failed" | "cancelled";
export type Task = { id: string; task_type: string; status: TaskStatus; error_code: string | null; created_at: string; completed_at: string | null };
type ProductInput = { name: string; description: string; target_audience?: string; website_url?: string };
type BrandProfileInput = { brand_name: string; positioning: string; voice: string };

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${apiBaseUrl}${path}`, { ...init, headers: { "Content-Type": "application/json", ...init?.headers } });
  const payload: unknown = await response.json().catch(() => null);
  if (!response.ok) {
    const detail = typeof payload === "object" && payload !== null && "detail" in payload ? String(payload.detail) : `Request failed with status ${response.status}.`;
    throw new ApiError(detail, response.status);
  }
  return payload as T;
}

export function createWorkspace(input: { name: string }): Promise<Workspace> { return request("/workspaces", { method: "POST", body: JSON.stringify(input) }); }
export function createProduct(workspaceId: string, input: ProductInput): Promise<Product> { return request(`/workspaces/${workspaceId}/products`, { method: "POST", body: JSON.stringify(input) }); }
export function upsertBrandProfile(workspaceId: string, productId: string, input: BrandProfileInput): Promise<BrandProfile> { return request(`/workspaces/${workspaceId}/products/${productId}/brand-profile`, { method: "PUT", body: JSON.stringify(input) }); }
export function generateStrategyBrief(workspaceId: string, productId: string): Promise<StrategyBrief> { return request(`/workspaces/${workspaceId}/products/${productId}/strategy-briefs`, { method: "POST" }); }
export function generateSeoStrategy(workspaceId: string, productId: string): Promise<SeoStrategy> { return request(`/workspaces/${workspaceId}/products/${productId}/seo-strategies`, { method: "POST" }); }
export function listSeoStrategies(workspaceId: string, productId: string): Promise<SeoStrategy[]> { return request(`/workspaces/${workspaceId}/products/${productId}/seo-strategies`); }
export function requestSeoApproval(workspaceId: string, strategyId: string): Promise<ApprovalRequest> { return request(`/workspaces/${workspaceId}/seo-strategies/${strategyId}/approval-requests`, { method: "POST" }); }
export function decideSeoApproval(workspaceId: string, strategyId: string, approvalId: string, decision: "approved" | "rejected"): Promise<ApprovalRequest> { return request(`/workspaces/${workspaceId}/seo-strategies/${strategyId}/approval-requests/${approvalId}/decision`, { method: "POST", body: JSON.stringify({ decision }) }); }
export function requestStrategyApproval(workspaceId: string, briefId: string): Promise<ApprovalRequest> { return request(`/workspaces/${workspaceId}/strategy-briefs/${briefId}/approval-requests`, { method: "POST" }); }
export function decideApproval(workspaceId: string, briefId: string, approvalId: string, decision: "approved" | "rejected"): Promise<ApprovalRequest> { return request(`/workspaces/${workspaceId}/strategy-briefs/${briefId}/approval-requests/${approvalId}/decision`, { method: "POST", body: JSON.stringify({ decision }) }); }
export function generateContent(workspaceId: string, productId: string, input: ContentRequestInput): Promise<ContentGeneration> { return request(`/workspaces/${workspaceId}/products/${productId}/content-requests`, { method: "POST", body: JSON.stringify(input) }); }
export function listContentBriefs(workspaceId: string, productId: string): Promise<ContentBrief[]> { return request(`/workspaces/${workspaceId}/products/${productId}/content-briefs`); }
export function listContentDrafts(workspaceId: string, productId: string): Promise<ContentDraft[]> { return request(`/workspaces/${workspaceId}/products/${productId}/content-drafts`); }
export function requestContentApproval(workspaceId: string, productId: string, draftId: string): Promise<ApprovalRequest> { return request(`/workspaces/${workspaceId}/products/${productId}/content-drafts/${draftId}/approval-requests`, { method: "POST" }); }
export function decideContentApproval(workspaceId: string, productId: string, draftId: string, approvalId: string, decision: "approved" | "rejected"): Promise<ApprovalRequest> { return request(`/workspaces/${workspaceId}/products/${productId}/content-drafts/${draftId}/approval-requests/${approvalId}/decision`, { method: "POST", body: JSON.stringify({ decision }) }); }
export function generateResearch(workspaceId: string, productId: string, input: ResearchRequestInput): Promise<ResearchGeneration> { return request(`/workspaces/${workspaceId}/products/${productId}/research-requests`, { method: "POST", body: JSON.stringify(input) }); }
export function listResearchArtifacts(workspaceId: string, productId: string): Promise<ResearchArtifact[]> { return request(`/workspaces/${workspaceId}/products/${productId}/research-artifacts`); }
export function requestResearchApproval(workspaceId: string, productId: string, artifactId: string): Promise<ApprovalRequest> { return request(`/workspaces/${workspaceId}/products/${productId}/research-artifacts/${artifactId}/approval-requests`, { method: "POST" }); }
export function decideResearchApproval(workspaceId: string, productId: string, artifactId: string, approvalId: string, decision: "approved" | "rejected"): Promise<ApprovalRequest> { return request(`/workspaces/${workspaceId}/products/${productId}/research-artifacts/${artifactId}/approval-requests/${approvalId}/decision`, { method: "POST", body: JSON.stringify({ decision }) }); }
export function listTasks(workspaceId: string): Promise<Task[]> { return request(`/workspaces/${workspaceId}/tasks`); }
