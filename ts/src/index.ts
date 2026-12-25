// Project Mate: the TypeScript client. Request and response types are generated from openapi/tracker.json
// (src/generated/tracker.ts) and calls are sent via openapi-fetch; this layer adds workspace/actor/session
// headers, idempotent retries, conditional ETag polling (304), timeouts and typed errors.
// Runs on Node 18+, Deno, Bun and browsers. Keep API keys on your server.
import createClient from "openapi-fetch";
import type { components, paths } from "./generated/tracker.js";

export { verifyWebhook, WebhookSignatureError } from "./webhooks.ts";
export type { VerifyWebhookOptions, WebhookEvent, WebhookEventType } from "./webhooks.ts";

type S = components["schemas"];

export type ActorKind = "agent" | "person";
export type Project = S["Project"];
export type NewProject = S["NewProject"];
export type ProjectResponse = S["ProjectResponse"];
export type ProjectList = S["ProjectList"];
export type ItemLink = S["ItemLink"];
export type Item = S["Item"];
export type NewItem = S["NewItem"];
export type ItemPatch = S["ItemPatch"];
export type RemoveItem = S["RemoveItem"];
export type ItemResponse = S["ItemResponse"];
export type ItemList = S["ItemList"];
export type Assignment = S["Assignment"];
export type Handoff = S["Handoff"];
export type Assigned = S["Assigned"];
export type Assign = S["Assign"];
export type AssignNext = S["AssignNext"];
export type Renew = S["Renew"];
export type HandoffNote = S["HandoffNote"];
export type AssignmentResponse = S["AssignmentResponse"];
export type Comment = S["Comment"];
export type NewComment = S["NewComment"];
export type CommentResponse = S["CommentResponse"];
export type CommentList = S["CommentList"];
export type HistoryEntry = S["HistoryEntry"];
export type HistoryList = S["HistoryList"];
export type Session = S["Session"];
export type SessionList = S["SessionList"];
export type SessionEnd = S["SessionEnd"];
export type SessionEnded = S["SessionEnded"];
export type SessionLabel = S["SessionLabel"];
export type SessionResponse = S["SessionResponse"];
export type ActorReleased = S["ActorReleased"];
export type Settings = S["Settings"];
export type SettingsPatch = S["SettingsPatch"];
export type SettingsResponse = S["SettingsResponse"];
export type Webhook = S["Webhook"];
export type NewWebhook = S["NewWebhook"];
export type WebhookPatch = S["WebhookPatch"];
export type WebhookResponse = S["WebhookResponse"];
export type WebhookList = S["WebhookList"];
export type Export = S["Export"];
export type DeleteReceipt = S["DeleteReceipt"];
export type NewEmbedToken = S["NewEmbedToken"];
export type EmbedToken = S["EmbedToken"];
export type ErrorData = S["ErrorData"];
export type { components, paths };

export type ListItemsResult =
  | { modified: true; items: Item[]; next_cursor?: string; etag?: string }
  | { modified: false; etag?: string };

export interface ContextOptions {
  /** Sent as AINS-Workspace. Left out: "default". */
  workspace?: string;
  /** Sent as AINS-Actor. Recorded in history, updated_by and comments. */
  actor?: string;
  /** Sent as AINS-Actor-Kind: "agent" (default) or "person". */
  actorKind?: ActorKind;
  /** Sent as AINS-Session. Ties assigned items to a run so endSession releases them. */
  session?: string;
}

export interface RequestOptions extends ContextOptions {
  /** Sent as Idempotency-Key on writes; kept identical across every retry. Default: random per write call. */
  idempotencyKey?: string;
  /** Cancels the call and its retries. Combined with timeoutMs. */
  signal?: AbortSignal;
}

export interface ClientOptions extends ContextOptions {
  apiKey: string;
  baseUrl?: string;
  /** Retries after the first try for network errors, 429, 5xx and 409 in_progress/busy. Default 2. A 429 whose
   *  Retry-After is longer than all retries left could wait is thrown at once. */
  maxRetries?: number;
  /** Per-try timeout in ms. Default 30 000. */
  timeoutMs?: number;
  /** Maximum delay between retries (Retry-After included) in ms. Default 60 000. */
  maxRetryDelayMs?: number;
  fetch?: typeof fetch;
  /** For tests: replaces the wait between retries. */
  sleep?: (ms: number) => Promise<void>;
}

export interface ListProjectsQuery {
  limit?: number;
  cursor?: string;
}

export interface ListItemsQuery {
  project_id?: string;
  status?: "backlog" | "in_progress" | "waiting" | "in_review" | "done" | string;
  /** Only waiting items that wait for a person, or for a problem to be fixed. */
  waiting_on?: "person" | "problem";
  priority?: "urgent" | "high" | "medium" | "low" | string;
  assignee?: string;
  owner?: ActorKind | string;
  tag?: string;
  q?: string;
  limit?: number;
  cursor?: string;
  /** Prior ETag sent as If-None-Match. Unchanged board answers { modified: false, etag } with no charge. */
  ifNoneMatch?: string;
}

export interface OrderedPageQuery {
  limit?: number;
  cursor?: string;
  order?: "asc" | "desc";
}

export interface ReleaseItemQuery {
  takeover?: boolean;
  reason?: string;
}

export interface ListSessionsQuery {
  limit?: number;
  cursor?: string;
  state?: "active" | "ended" | "gone";
  actor?: string;
}

export class ProjectMateError extends Error {
  /** HTTP status; 0 when no answer came. */
  status: number;
  code: string;
  detail?: string;
  data?: ErrorData;
  requestId?: string;
  retryAfterMs?: number;
  idempotencyKey?: string;
  constructor(message: string, status: number, code: string, detail?: string, data?: ErrorData, requestId?: string) {
    super(message);
    this.name = new.target.name;
    this.status = status;
    this.code = code;
    this.detail = detail;
    this.data = data;
    this.requestId = requestId;
  }
}

export class InvalidRequestError extends ProjectMateError {}
export class AuthenticationError extends ProjectMateError {}
export class BalanceEmptyError extends ProjectMateError {}
export class ForbiddenError extends ProjectMateError {}
export class NotFoundError extends ProjectMateError {}
export class ConflictError extends ProjectMateError {}

/** 409 version_conflict: stale expected_version. Read currentVersion and retry after inspecting changes. */
export class VersionConflictError extends ConflictError {
  currentVersion?: number;
  constructor(message: string, status: number, code: string, detail?: string, data?: ErrorData, requestId?: string) {
    super(message, status, code, detail, data, requestId);
    if (typeof data?.current_version === "number") this.currentVersion = data.current_version;
  }
}

/** 409 conflict (detail: assigned): another actor holds the item. */
export class AssignedConflictError extends ConflictError {
  holder?: string;
  session?: string;
  leaseUntil?: string;
  state?: ErrorData["state"];
  constructor(message: string, status: number, code: string, detail?: string, data?: ErrorData, requestId?: string) {
    super(message, status, code, detail, data, requestId);
    this.holder = data?.holder;
    this.session = data?.session;
    this.leaseUntil = data?.lease_until;
    this.state = data?.state;
  }
}

export class IdempotencyConflictError extends ConflictError {}
/** 409 conflict (detail: in_progress): retried with backoff and the same Idempotency-Key. (409 detail: busy is ConflictError and also retried.) */
export class IdempotencyInProgressError extends IdempotencyConflictError {}
export class PreconditionFailedError extends ProjectMateError {}
export class TooLargeError extends ProjectMateError {}
export class RateLimitError extends ProjectMateError {}
export class UnavailableError extends ProjectMateError {}
export class ConnectionError extends ProjectMateError {}
export class InvalidResponseError extends ProjectMateError {}

const BY_STATUS: Record<number, typeof ProjectMateError> = {
  400: InvalidRequestError,
  401: AuthenticationError,
  402: BalanceEmptyError,
  403: ForbiddenError,
  404: NotFoundError,
  409: ConflictError,
  412: PreconditionFailedError,
  413: TooLargeError,
  415: InvalidRequestError,
  422: InvalidRequestError,
  429: RateLimitError,
};

const retryable = (e: ProjectMateError): boolean =>
  e.status === 0 || e.status === 429 || e.status >= 500 || e instanceof IdempotencyInProgressError || (e.status === 409 && e.detail === "busy");

/** Project Mate's public address (config/hosts.json "projects"). */
export const DEFAULT_BASE_URL = "https://projects.ai-no-te.io";

type Init = { headers: Record<string, string>; signal: AbortSignal; parseAs: "text" };
type Sent = { data?: unknown; error?: unknown; response: Response };

export class ProjectMate {
  #apiKey: string;
  private readonly baseUrl: string;
  private readonly defaults: ContextOptions;
  private readonly maxRetries: number;
  private readonly timeoutMs: number;
  private readonly maxDelay: number;
  private readonly fetchImpl?: typeof fetch;
  private readonly sleep?: (ms: number) => Promise<void>;
  private readonly api: ReturnType<typeof createClient<paths>>;

  constructor(opts: ClientOptions) {
    if (!opts?.apiKey) throw new Error("apiKey is required: create one in the console.");
    const maxRetries = opts.maxRetries ?? 2;
    const timeoutMs = opts.timeoutMs ?? 30_000;
    const maxDelay = opts.maxRetryDelayMs ?? 60_000;
    if (!Number.isInteger(maxRetries) || maxRetries < 0) throw new RangeError("maxRetries must be an integer >= 0.");
    if (!Number.isFinite(timeoutMs) || timeoutMs <= 0) throw new RangeError("timeoutMs must be > 0.");
    if (!Number.isFinite(maxDelay) || maxDelay < 0) throw new RangeError("maxRetryDelayMs must be >= 0.");
    this.#apiKey = opts.apiKey;
    this.baseUrl = (opts.baseUrl ?? DEFAULT_BASE_URL).replace(/\/+$/, "");
    this.defaults = { workspace: opts.workspace, actor: opts.actor, actorKind: opts.actorKind, session: opts.session };
    this.maxRetries = maxRetries;
    this.timeoutMs = timeoutMs;
    this.maxDelay = maxDelay;
    this.fetchImpl = opts.fetch;
    this.sleep = opts.sleep;
    const f = opts.fetch ?? globalThis.fetch.bind(globalThis);
    this.api = createClient<paths>({ baseUrl: this.baseUrl, fetch: (req: Request) => f(req), pathSerializer });
  }

  /** Returns a new client sharing this configuration with overridden workspace, actor, actorKind or session defaults. */
  withContext(ctx: ContextOptions): ProjectMate {
    return new ProjectMate({
      apiKey: this.#apiKey,
      baseUrl: this.baseUrl,
      workspace: ctx.workspace ?? this.defaults.workspace,
      actor: ctx.actor ?? this.defaults.actor,
      actorKind: ctx.actorKind ?? this.defaults.actorKind,
      session: ctx.session ?? this.defaults.session,
      maxRetries: this.maxRetries,
      timeoutMs: this.timeoutMs,
      maxRetryDelayMs: this.maxDelay,
      fetch: this.fetchImpl,
      sleep: this.sleep,
    });
  }

  // ---- Projects ------------------------------------------------------------------------------------------------

  listProjects(q: ListProjectsQuery = {}, o?: RequestOptions): Promise<ProjectList> {
    return this.send(o, (init) => this.api.GET("/tracker/v1/projects", { ...init, params: { query: defined(q) } }));
  }

  createProject(body: NewProject, o?: RequestOptions): Promise<ProjectResponse> {
    return this.send(o, (init) => this.api.POST("/tracker/v1/projects", { ...init, body }), { write: true });
  }

  // ---- Items ---------------------------------------------------------------------------------------------------

  /** Lists one page of items. Pass `ifNoneMatch` from a prior result's `etag` for free 304 conditional polling. */
  async listItems(q: ListItemsQuery = {}, o?: RequestOptions): Promise<ListItemsResult> {
    const { ifNoneMatch, ...query } = q;
    const extra: Record<string, string> = ifNoneMatch ? { "if-none-match": ifNoneMatch } : {};
    const { status, data, etag } = await this.sendRaw<ItemList>(
      o,
      (init) => this.api.GET("/tracker/v1/items", { ...init, params: { query: defined(query) } }),
      { extraHeaders: extra, accept304: true },
    );
    if (status === 304) return { modified: false, etag };
    return { modified: true, items: data?.items ?? [], ...(data?.next_cursor ? { next_cursor: data.next_cursor } : {}), etag };
  }

  /** Iterates every matching item across pages. */
  async *iterItems(q: Omit<ListItemsQuery, "cursor" | "ifNoneMatch"> = {}, o?: RequestOptions): AsyncGenerator<Item> {
    let cursor: string | undefined;
    do {
      const page = await this.listItems({ ...q, cursor }, o);
      if (!page.modified) return;
      yield* page.items;
      cursor = page.next_cursor;
    } while (cursor);
  }

  createItem(body: NewItem, o?: RequestOptions): Promise<ItemResponse> {
    return this.send(o, (init) => this.api.POST("/tracker/v1/items", { ...init, body }), { write: true });
  }

  getItem(id: string, o?: RequestOptions): Promise<ItemResponse> {
    const safeId = assertPathSeg(id, "id");
    return this.send(o, (init) => this.api.GET("/tracker/v1/items/{id}", { ...init, params: { path: { id: safeId } } }));
  }

  updateItem(id: string, body: ItemPatch, o?: RequestOptions): Promise<ItemResponse> {
    const safeId = assertPathSeg(id, "id");
    return this.send(o, (init) => this.api.PATCH("/tracker/v1/items/{id}", { ...init, params: { path: { id: safeId } }, body }), { write: true });
  }

  async removeItem(id: string, q: { expected_version?: number } = {}, o?: RequestOptions): Promise<void> {
    const safeId = assertPathSeg(id, "id");
    await this.sendRaw(
      o,
      (init) => this.api.DELETE("/tracker/v1/items/{id}", { ...init, params: { path: { id: safeId }, query: defined(q) } }),
      { write: true, emptyOk: true },
    );
  }

  // ---- Assignment & hand-offs ----------------------------------------------------------------------------------

  /** Takes the next free item matching `body.filter`, or returns `null` when nothing matched (HTTP 204). */
  async assignNext(body: AssignNext = {}, o?: RequestOptions): Promise<Assigned | null> {
    const { status, data } = await this.sendRaw<Assigned>(
      o,
      (init) => this.api.POST("/tracker/v1/items/assign-next", { ...init, body }),
      { write: true, emptyOk: true },
    );
    return status === 204 ? null : (data ?? null);
  }

  assignItem(id: string, body: Assign = {}, o?: RequestOptions): Promise<Assigned> {
    const safeId = assertPathSeg(id, "id");
    return this.send(o, (init) => this.api.POST("/tracker/v1/items/{id}/assign", { ...init, params: { path: { id: safeId } }, body }), { write: true });
  }

  setHandoffNote(id: string, body: HandoffNote, o?: RequestOptions): Promise<AssignmentResponse> {
    const safeId = assertPathSeg(id, "id");
    return this.send(o, (init) => this.api.PATCH("/tracker/v1/items/{id}/assign", { ...init, params: { path: { id: safeId } }, body }), { write: true });
  }

  async releaseItem(id: string, q: ReleaseItemQuery = {}, o?: RequestOptions): Promise<void> {
    const safeId = assertPathSeg(id, "id");
    await this.sendRaw(
      o,
      (init) => this.api.DELETE("/tracker/v1/items/{id}/assign", { ...init, params: { path: { id: safeId }, query: defined(q) } }),
      { write: true, emptyOk: true },
    );
  }

  renewAssignment(id: string, body: Renew = {}, o?: RequestOptions): Promise<AssignmentResponse> {
    const safeId = assertPathSeg(id, "id");
    return this.send(o, (init) => this.api.POST("/tracker/v1/items/{id}/assign/renew", { ...init, params: { path: { id: safeId } }, body }), { write: true });
  }

  // ---- Comments & history --------------------------------------------------------------------------------------

  listComments(id: string, q: OrderedPageQuery = {}, o?: RequestOptions): Promise<CommentList> {
    const safeId = assertPathSeg(id, "id");
    return this.send(o, (init) => this.api.GET("/tracker/v1/items/{id}/comments", { ...init, params: { path: { id: safeId }, query: defined(q) } }));
  }

  addComment(id: string, body: NewComment, o?: RequestOptions): Promise<CommentResponse> {
    const safeId = assertPathSeg(id, "id");
    return this.send(o, (init) => this.api.POST("/tracker/v1/items/{id}/comments", { ...init, params: { path: { id: safeId } }, body }), { write: true });
  }

  listHistory(id: string, q: OrderedPageQuery = {}, o?: RequestOptions): Promise<HistoryList> {
    const safeId = assertPathSeg(id, "id");
    return this.send(o, (init) => this.api.GET("/tracker/v1/items/{id}/history", { ...init, params: { path: { id: safeId }, query: defined(q) } }));
  }

  // ---- Sessions & actors ---------------------------------------------------------------------------------------

  listSessions(q: ListSessionsQuery = {}, o?: RequestOptions): Promise<SessionList> {
    return this.send(o, (init) => this.api.GET("/tracker/v1/sessions", { ...init, params: { query: defined(q) } }));
  }

  endSession(id: string, body: SessionEnd = {}, o?: RequestOptions): Promise<SessionEnded> {
    const safeId = assertPathSeg(id, "id");
    return this.send(o, (init) => this.api.POST("/tracker/v1/sessions/{id}/end", { ...init, params: { path: { id: safeId } }, body }), { write: true });
  }

  labelSession(id: string, body: SessionLabel, o?: RequestOptions): Promise<SessionResponse> {
    const safeId = assertPathSeg(id, "id");
    return this.send(o, (init) => this.api.PATCH("/tracker/v1/sessions/{id}", { ...init, params: { path: { id: safeId } }, body }), { write: true });
  }

  releaseActorAssignments(actorId: string, o?: RequestOptions): Promise<ActorReleased> {
    const safeId = assertPathSeg(actorId, "actorId");
    return this.send(o, (init) => this.api.DELETE("/tracker/v1/actors/{id}/assignments", { ...init, params: { path: { id: safeId } } }), { write: true });
  }

  // ---- Workspace & embed ---------------------------------------------------------------------------------------

  getSettings(o?: RequestOptions): Promise<SettingsResponse> {
    return this.send(o, (init) => this.api.GET("/tracker/v1/workspace/settings", init));
  }

  setSettings(body: SettingsPatch, o?: RequestOptions): Promise<SettingsResponse> {
    return this.send(o, (init) => this.api.PATCH("/tracker/v1/workspace/settings", { ...init, body }), { write: true });
  }

  listWebhooks(o?: RequestOptions): Promise<WebhookList> {
    return this.send(o, (init) => this.api.GET("/tracker/v1/workspace/webhooks", init));
  }

  createWebhook(body: NewWebhook, o?: RequestOptions): Promise<WebhookResponse> {
    return this.send(o, (init) => this.api.POST("/tracker/v1/workspace/webhooks", { ...init, body }), { write: true });
  }

  updateWebhook(id: string, body: WebhookPatch, o?: RequestOptions): Promise<WebhookResponse> {
    const safeId = assertPathSeg(id, "id");
    return this.send(o, (init) => this.api.PATCH("/tracker/v1/workspace/webhooks/{id}", { ...init, params: { path: { id: safeId } }, body }), { write: true });
  }

  async deleteWebhook(id: string, o?: RequestOptions): Promise<void> {
    const safeId = assertPathSeg(id, "id");
    await this.sendRaw(
      o,
      (init) => this.api.DELETE("/tracker/v1/workspace/webhooks/{id}", { ...init, params: { path: { id: safeId } } }),
      { write: true, emptyOk: true },
    );
  }

  exportWorkspace(q: ListProjectsQuery = {}, o?: RequestOptions): Promise<Export> {
    return this.send(o, (init) => this.api.GET("/tracker/v1/workspace/export", { ...init, params: { query: defined(q) } }));
  }

  deleteWorkspace(o?: RequestOptions): Promise<DeleteReceipt> {
    return this.send(o, (init) => this.api.DELETE("/tracker/v1/workspace", init), { write: true });
  }

  /** Mints a single-use short-lived embed token from your server for a browser page on your allowed-origins list. */
  mintEmbedToken(body: NewEmbedToken, o?: RequestOptions): Promise<EmbedToken> {
    return this.send(o, (init) => this.api.POST("/tracker/v1/embed/tokens", { ...init, body }));
  }

  openapi(o?: RequestOptions): Promise<Record<string, unknown>> {
    return this.send(o, (init) => this.api.GET("/tracker/v1/openapi.json", init), { skipContext: true });
  }

  // ---- Transport -----------------------------------------------------------------------------------------------

  private async send<T>(
    o: RequestOptions | undefined,
    call: (init: Init) => Promise<Sent>,
    how: { write?: boolean; skipContext?: boolean } = {},
  ): Promise<T> {
    const { data } = await this.sendRaw<T>(o, call, how);
    return data as T;
  }

  private async sendRaw<T>(
    o: RequestOptions = {},
    call: (init: Init) => Promise<Sent>,
    how: { write?: boolean; emptyOk?: boolean; accept304?: boolean; extraHeaders?: Record<string, string>; skipContext?: boolean } = {},
  ): Promise<{ status: number; data?: T; etag?: string }> {
    const headers: Record<string, string> = {
      accept: "application/json",
      authorization: `Bearer ${this.#apiKey}`,
      ...(how.extraHeaders ?? {}),
    };
    if (!how.skipContext) {
      const ws = o.workspace ?? this.defaults.workspace;
      const actor = o.actor ?? this.defaults.actor;
      const kind = o.actorKind ?? this.defaults.actorKind;
      const session = o.session ?? this.defaults.session;
      if (ws) headers["ains-workspace"] = ws;
      if (actor) headers["ains-actor"] = actor;
      if (kind) headers["ains-actor-kind"] = kind;
      if (session) headers["ains-session"] = session;
      for (const [name, value] of Object.entries({ workspace: ws, actor, session })) assertHeaderId(value, name);
    }
    if (how.write) headers["idempotency-key"] = o.idempotencyKey || newKey();
    const key = headers["idempotency-key"];
    const withKey = <E extends ProjectMateError>(e: E): E => {
      if (key) e.idempotencyKey = key;
      return e;
    };

    let last: ProjectMateError | undefined;
    for (let attempt = 0; attempt <= this.maxRetries; attempt++) {
      if (attempt > 0) await this.wait(this.delay(attempt, last), o.signal);
      const timeout = AbortSignal.timeout(this.timeoutMs);
      const signal = o.signal ? anySignal([o.signal, timeout]) : timeout;
      let sent: Sent;
      try {
        sent = await call({ headers, signal, parseAs: "text" });
      } catch (e: any) {
        if (o.signal?.aborted) throw o.signal.reason ?? e;
        if (e instanceof RangeError) throw e;
        last = timeout.aborted
          ? withKey(new ConnectionError(`No answer within ${this.timeoutMs} ms.`, 0, "timeout"))
          : withKey(new ConnectionError(`Could not reach the API: ${e?.cause?.code ?? e?.name ?? "error"}.`, 0, "connection_error"));
        continue;
      }

      const res = sent.response;
      const rid = res.headers.get("x-request-id") ?? undefined;
      const etag = res.headers.get("etag") ?? undefined;

      if (how.accept304 && res.status === 304) return { status: 304, etag };
      if (res.ok) {
        if (how.emptyOk && (res.status === 204 || !sent.data)) return { status: res.status, etag };
        try {
          return { status: res.status, data: JSON.parse(sent.data as string) as T, etag };
        } catch {
          throw withKey(new InvalidResponseError(`The API answered ${res.status} with a body that is not JSON.`, res.status, "invalid_response", undefined, undefined, rid));
        }
      }

      let rawErr: any = sent.error;
      if (typeof rawErr === "string") {
        try { rawErr = JSON.parse(rawErr); } catch { rawErr = {}; }
      }
      const err: any = typeof rawErr === "object" && rawErr !== null ? rawErr.error ?? {} : {};
      const code = typeof err.code === "string" ? err.code : `http_${res.status}`;
      const detail = typeof err.detail === "string" ? err.detail : undefined;
      const data = typeof err.data === "object" && err.data !== null ? (err.data as ErrorData) : undefined;
      const msg = typeof err.message === "string" ? err.message : `HTTP ${res.status}`;
      const reqId = rid ?? (typeof err.request_id === "string" ? err.request_id : undefined);

      const Cls = classifyError(res.status, code, detail, msg);
      last = withKey(new Cls(msg, res.status, code, detail, data, reqId));
      last.retryAfterMs = retryAfter(res.headers.get("retry-after"), data?.retry_after);
      if (!retryable(last)) throw last;
      // a limit that outlasts every retry left (a day's calls used up): say so now, not after minutes of waiting
      if (res.status === 429 && (last.retryAfterMs ?? 0) > this.maxDelay * (this.maxRetries - attempt) + 1000) throw last;
    }
    throw last!;
  }

  private delay(attempt: number, last?: ProjectMateError): number {
    if (last?.retryAfterMs !== undefined) return Math.min(last.retryAfterMs, this.maxDelay);
    const base = Math.min(8000, 500 * 2 ** (attempt - 1));
    return Math.min(this.maxDelay, base + Math.floor(Math.random() * 100));
  }

  private async wait(ms: number, signal?: AbortSignal): Promise<void> {
    if (signal?.aborted) throw signal.reason;
    if (this.sleep) await this.sleep(ms);
    else {
      await new Promise<void>((ok, bad) => {
        const t = setTimeout(() => { signal?.removeEventListener("abort", stop); ok(); }, ms);
        const stop = () => { clearTimeout(t); bad(signal!.reason); };
        signal?.addEventListener("abort", stop, { once: true });
      });
    }
    if (signal?.aborted) throw signal.reason;
  }
}

function classifyError(status: number, code: string, detail?: string, message?: string): typeof ProjectMateError {
  if (code === "version_conflict") return VersionConflictError;
  if (status === 409 && detail === "assigned") return AssignedConflictError;
  if (status === 409 && detail === "in_progress") return IdempotencyInProgressError;
  if (status === 409 && (detail === "idempotency_result_unavailable" || (detail === "key_taken" && /idempotency/i.test(message ?? "")))) {
    return IdempotencyConflictError;
  }
  return BY_STATUS[status] ?? (status >= 500 ? UnavailableError : ProjectMateError);
}

/** Rejects empty, dot-segment, slash, percent, whitespace, or control-char path segments before request construction. */
function assertPathSeg(val: string, name: string): string {
  if (typeof val !== "string" || !val || val === "." || val === ".." || /[/\\%\s\x00-\x1f\x7f]/.test(val)) {
    throw new RangeError(`${name} must be a single non-empty path segment without '/', '\\\\', '%', whitespace, or dot segments.`);
  }
  return val;
}

/** These ids travel as headers, and fetch refuses other characters with a bare TypeError that looks like a network fault. */
function assertHeaderId(val: string | undefined, name: string): void {
  if (val && /[^\x21-\x7e]/.test(val)) {
    throw new RangeError(`${name} can only have the letters A-Z and a-z, digits and marks such as . _ : @ - (put a name in another script in a title or a comment).`);
  }
}

/** Path ids as they are when valid, so ':', '@', and '+' in actor/session ids stay unencoded as expected. */
function pathSerializer(pathname: string, params: Record<string, unknown>): string {
  return pathname.replace(/\{([^}]+)\}/g, (_m, name) => {
    const v = assertPathSeg(String(params[name] ?? ""), name);
    return /^[A-Za-z0-9._:@+-]+$/.test(v) ? v : encodeURIComponent(v);
  });
}

function newKey(): string {
  const c = (globalThis as any).crypto;
  if (c?.randomUUID) return "pm_" + c.randomUUID();
  return "pm_" + Date.now().toString(36) + Math.random().toString(36).slice(2);
}

function anySignal(signals: AbortSignal[]): AbortSignal {
  if (typeof (AbortSignal as any).any === "function") return AbortSignal.any(signals);
  const c = new AbortController();
  for (const s of signals) {
    if (s.aborted) { c.abort(s.reason); break; }
    s.addEventListener("abort", () => c.abort(s.reason), { once: true });
  }
  return c.signal;
}

function retryAfter(header: string | null, dataRetry?: number | string): number | undefined {
  const raw = header ?? (dataRetry !== undefined ? String(dataRetry) : null);
  if (!raw) return undefined;
  const s = Number(raw);
  if (Number.isFinite(s)) return Math.max(0, s * 1000);
  const at = Date.parse(raw);
  return Number.isFinite(at) ? Math.max(0, at - Date.now()) : undefined;
}

function defined<T extends object>(q: T): T {
  return Object.fromEntries(Object.entries(q).filter(([, v]) => v !== undefined && v !== null)) as T;
}
