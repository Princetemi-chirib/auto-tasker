import type { Env } from "../../config.js";
import { isPlatformConfigured } from "../../config.js";
import type { Task } from "../../core/types.js";
import { BasePlatformAdapter } from "../base.js";

/**
 * Adapter for Outlier (outlier.ai) — AI training & evaluation tasks.
 * TODO: Wire browser automation or API once auth flow is defined.
 */
export class OutlierAdapter extends BasePlatformAdapter {
  readonly id = "outlier" as const;
  readonly name = "Outlier";

  constructor(env: Env) {
    super(env);
  }

  isConfigured(): boolean {
    return isPlatformConfigured("outlier", this.env);
  }

  async fetchTasks(): Promise<Task[]> {
    // Placeholder — implement session login + task scraping
    console.log(`[${this.name}] fetchTasks — not yet implemented`);
    return [];
  }

  protected async submitResult(_task: Task, _output: string): Promise<void> {
    // Placeholder — implement form submission on Outlier
    console.log(`[${this.name}] submitResult — not yet implemented`);
  }
}
