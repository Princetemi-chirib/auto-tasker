import type { Env } from "../../config.js";
import { isPlatformConfigured } from "../../config.js";
import type { Task } from "../../core/types.js";
import { BasePlatformAdapter } from "../base.js";

/**
 * Adapter for Handshake — student job & gig platform.
 * TODO: Wire browser automation or API once auth flow is defined.
 */
export class HandshakeAdapter extends BasePlatformAdapter {
  readonly id = "handshake" as const;
  readonly name = "Handshake";

  constructor(env: Env) {
    super(env);
  }

  isConfigured(): boolean {
    return isPlatformConfigured("handshake", this.env);
  }

  async fetchTasks(): Promise<Task[]> {
    // Placeholder — implement session login + application/task scraping
    console.log(`[${this.name}] fetchTasks — not yet implemented`);
    return [];
  }

  protected async submitResult(_task: Task, _output: string): Promise<void> {
    // Placeholder — implement submission on Handshake
    console.log(`[${this.name}] submitResult — not yet implemented`);
  }
}
