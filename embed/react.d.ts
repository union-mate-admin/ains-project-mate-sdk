import type { CSSProperties, ForwardRefExoticComponent, RefAttributes, RefObject } from "react";
import type { CommandName, ItemViewConfig, Listener, ViewConfig } from "./index";

export interface EmbedHandle { trigger(type: CommandName, payload?: unknown): Promise<boolean> }
export interface EmbedProps {
  className?: string; style?: CSSProperties;
  onInit?: Listener; onAuthInit?: Listener; onLoad?: Listener; onItemSelect?: Listener; onItemChange?: Listener;
  onResize?: Listener; onAuthExpire?: Listener; onError?: Listener; onAll?: Listener;
}
type Component<C> = ForwardRefExoticComponent<C & EmbedProps & RefAttributes<EmbedHandle>>;
export const BoardEmbed: Component<ViewConfig>;
export const ListEmbed: Component<ViewConfig>;
export const MapEmbed: Component<ViewConfig>;
export const SessionsEmbed: Component<ViewConfig>;
export const ItemEmbed: Component<ItemViewConfig>;
/** A ref whose `current.trigger(...)` sends commands to the board. */
export function useEmbedRef(): RefObject<EmbedHandle | null>;
