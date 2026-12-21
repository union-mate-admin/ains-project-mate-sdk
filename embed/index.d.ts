export type EventType = "loaded" | "item_selected" | "item_changed" | "resize" | "error";
export type CommandType = "navigate" | "filter" | "refresh" | "theme" | "locale";
export type View = "board" | "list" | "item" | "map" | "sessions";
export type Locale = "en" | "ja";

export interface ThemeTokens {
  bg?: string; surface?: string; fg?: string; muted?: string; accent?: string; danger?: string; warn?: string; ok?: string; border?: string;
  /** 0px to 64px */ radius?: string;
  font?: "system" | "serif" | "mono";
  /** 11px to 18px */ font_size?: string;
  density?: "compact" | "cozy";
  scheme?: "light" | "dark" | "system";
}
export interface InitConfig {
  /** Where the embed is served from, such as "https://api.example.com". https only (http for localhost). */
  host: string;
  embedId: string;
  /** Returns a fresh token minted by YOUR server. Called when the embed is ready and whenever it asks again. */
  getAuthToken: () => Promise<string>;
  theme?: ThemeTokens;
  locale?: Locale;
}
export interface EmbedOptions {
  theme?: ThemeTokens;
  locale?: Locale;
  filter?: { status?: string; priority?: string; tag?: string; assignee?: string; q?: string; project_id?: string };
  projectId?: string;
  /** Let the frame grow with its content (default: it fills its element). */
  autoHeight?: boolean;
  title?: string;
}
export interface Handle {
  on(type: EventType, cb: (payload: any) => void): Handle;
  off(type: EventType, cb: (payload: any) => void): Handle;
  trigger(type: CommandType, payload?: Record<string, unknown>): void;
  destroy(): void;
}
export function init(config: InitConfig): void;
export function embedBoard(el: HTMLElement, opts?: EmbedOptions): Handle;
export function embedList(el: HTMLElement, opts?: EmbedOptions): Handle;
export function embedItem(el: HTMLElement, opts: EmbedOptions & { itemId: string }): Handle;
export function embedMap(el: HTMLElement, opts?: EmbedOptions): Handle;
export function embedSessions(el: HTMLElement, opts?: EmbedOptions): Handle;
