import type { Env } from "../config.js";
import type { PlatformAdapter, PlatformId } from "../core/types.js";
import { HandshakeAdapter } from "./handshake/adapter.js";
import { OutlierAdapter } from "./outlier/adapter.js";

export function createAdapters(env: Env): PlatformAdapter[] {
  return [new OutlierAdapter(env), new HandshakeAdapter(env)];
}

export function getAdapter(
  adapters: PlatformAdapter[],
  id: PlatformId
): PlatformAdapter | undefined {
  return adapters.find((a) => a.id === id);
}

export { OutlierAdapter } from "./outlier/adapter.js";
export { HandshakeAdapter } from "./handshake/adapter.js";
