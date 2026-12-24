// Types of ains-project-mate-embed 1.x.
export type View = "board" | "list" | "item" | "map" | "sessions";
export type Locale = "en" | "ja";

/** Colours, shape and type of the board. Values that are not valid are dropped and reported as an `error` event. */
export interface ThemeTokens {
  bg?: string; surface?: string; fg?: string; muted?: string; accent?: string; danger?: string; warn?: string; ok?: string;
  border?: string; radius?: string; font?: "system" | "serif" | "mono"; font_size?: string; density?: "compact" | "cozy";
  scheme?: "light" | "dark" | "system";
}
export interface Word { text?: string; tip?: string }
/** Your own wording, by name: `{ "status.backlog": "To do", "ui.add": { text: "New", tip: "Add a task" } }`. */
export type Strings = Record<string, string | Word>;
export interface Filter { status?: string; priority?: string; tag?: string; assignee?: string; q?: string; project_id?: string }
export interface Customizations {
  style?: { variables?: ThemeTokens };
  content?: { strings?: Strings };
}

export interface EmbedConfig {
  /** Origin the board is served from, such as "https://api.example.com". */
  host: string;
  embedId: string;
  /** Returns a fresh single-use token issued by YOUR server. Called when a board opens and before its session ends. */
  getAuthToken: () => Promise<string>;
  /** Renew the session by itself (default true). When false you get `AuthStatus.Expired`, and `login()` renews. */
  autoLogin?: boolean;
  /** Look and wording of every board on the page. */
  customizations?: Customizations;
  locale?: Locale;
  /** @deprecated use `customizations.style.variables` */
  theme?: ThemeTokens;
}
export interface ViewConfig {
  /** On top of the page-wide ones given to `init`. */
  customizations?: Customizations;
  locale?: Locale;
  filter?: Filter;
  projectId?: string;
  /** Show only these actions. */
  visibleActions?: ActionName[];
  /** Hide these actions. This is looks only: what a person may do is set by the token's `scopes`. */
  hiddenActions?: ActionName[];
  /** Size of the frame; a number is pixels (default: it fills its element). */
  frameParams?: { width?: string | number; height?: string | number };
  /** Let the frame grow with its content. */
  autoHeight?: boolean;
  /** Name of the frame for screen readers (default "Board"). */
  title?: string;
  /** @deprecated use `customizations.style.variables` */
  theme?: ThemeTokens;
}
export interface ItemViewConfig extends ViewConfig { itemId: string }

export enum EmbedEvent {
  Init = "init", AuthInit = "authenticated", Load = "loaded", ItemSelect = "item_selected", ItemChange = "item_changed",
  Resize = "resize", AuthExpire = "auth_expired", Error = "error", All = "*",
}
export enum HostEvent {
  Navigate = "navigate", Filter = "filter", Refresh = "refresh", SetTheme = "theme", SetLocale = "locale",
  SetHiddenActions = "actions", SetStrings = "strings",
}
export enum Action {
  CreateItem = "create_item", CreateProject = "create_project", Move = "move", Edit = "edit", Assign = "assign", TakeOver = "take_over",
  Comment = "comment", Remove = "remove", EndSession = "end_session", Filter = "filter",
}
export enum AuthStatus { Success = "success", Failure = "failure", Expired = "expired", Logout = "logout" }
export type EventName = `${EmbedEvent}`;
export type CommandName = `${HostEvent}`;
export type ActionName = `${Action}`;
export type Listener = (payload: any, type: string) => void;

export interface AuthEmitter {
  on(status: `${AuthStatus}`, cb: (detail?: string) => void): AuthEmitter;
  off(status: `${AuthStatus}`, cb: (detail?: string) => void): AuthEmitter;
}
/** Once per page, before any board. */
export function init(config: EmbedConfig): AuthEmitter;
/** Clears every open board and asks for no more tokens. Call it when your user signs out. */
export function logout(): void;
/** Signs the open boards in again, after `logout()` or `AuthStatus.Expired`. */
export function login(): void;

export interface Embed {
  on(type: EventName, cb: Listener): this;
  off(type: EventName, cb: Listener): this;
  /** Puts the board on the page. */
  render(): this;
  /** Resolves true when the board has taken the command, false when it was not valid or not taken within 10 s. */
  trigger(type: CommandName, payload?: unknown): Promise<boolean>;
  destroy(): void;
}
type Where = string | HTMLElement;
export const BoardEmbed: new (el: Where, config?: ViewConfig) => Embed;
export const ListEmbed: new (el: Where, config?: ViewConfig) => Embed;
export const MapEmbed: new (el: Where, config?: ViewConfig) => Embed;
export const SessionsEmbed: new (el: Where, config?: ViewConfig) => Embed;
export const ItemEmbed: new (el: Where, config: ItemViewConfig) => Embed;

/** @deprecated use `new BoardEmbed(el, config).render()` */
export function embedBoard(el: HTMLElement, config?: ViewConfig): Embed;
/** @deprecated use `new ListEmbed(el, config).render()` */
export function embedList(el: HTMLElement, config?: ViewConfig): Embed;
/** @deprecated use `new MapEmbed(el, config).render()` */
export function embedMap(el: HTMLElement, config?: ViewConfig): Embed;
/** @deprecated use `new SessionsEmbed(el, config).render()` */
export function embedSessions(el: HTMLElement, config?: ViewConfig): Embed;
/** @deprecated use `new ItemEmbed(el, config).render()` */
export function embedItem(el: HTMLElement, config: ItemViewConfig): Embed;
