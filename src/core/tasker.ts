import type { Env } from "../config.js";
import type { PlatformAdapter, PlatformId, TaskResult, TaskerOptions } from "./types.js";
import { createAdapters } from "../platforms/index.js";

const DEFAULT_INSTRUCTIONS =
  "Complete this task accurately. Follow platform guidelines. Return only the final answer or submission text.";

export class Tasker {
  private readonly adapters: PlatformAdapter[];

  constructor(
    private readonly env: Env,
    options: TaskerOptions = {}
  ) {
    const all = createAdapters(env);
    this.adapters =
      options.platforms?.length
        ? all.filter((a) => options.platforms!.includes(a.id))
        : all;
  }

  getActivePlatforms(): PlatformAdapter[] {
    return this.adapters.filter((a) => a.isConfigured());
  }

  async run(options: TaskerOptions = {}): Promise<TaskResult[]> {
    const results: TaskResult[] = [];
    const active = this.getActivePlatforms();

    if (active.length === 0) {
      console.warn("No platforms configured. Set credentials in .env (see .env.example).");
      return results;
    }

    for (const adapter of active) {
      console.log(`\n── ${adapter.name} ──`);
      const tasks = await adapter.fetchTasks();

      if (tasks.length === 0) {
        console.log(`  No tasks found.`);
        continue;
      }

      for (const task of tasks) {
        console.log(`  → ${task.title}`);

        if (options.dryRun) {
          results.push({
            taskId: task.id,
            platform: task.platform,
            status: "skipped",
          });
          continue;
        }

        const result = await adapter.completeTask(task, DEFAULT_INSTRUCTIONS);
        results.push(result);
        console.log(`    ${result.status}${result.error ? `: ${result.error}` : ""}`);
      }
    }

    return results;
  }

  async runPlatform(platformId: PlatformId, dryRun = false): Promise<TaskResult[]> {
    return this.run({ platforms: [platformId], dryRun });
  }
}
