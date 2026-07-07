import { Agent } from "@cursor/sdk";
import type { Env } from "../config.js";
import type { PlatformAdapter, Task, TaskResult } from "../core/types.js";

export abstract class BasePlatformAdapter implements PlatformAdapter {
  abstract readonly id: PlatformAdapter["id"];
  abstract readonly name: string;

  constructor(protected readonly env: Env) {}

  abstract isConfigured(): boolean;
  abstract fetchTasks(): Promise<Task[]>;

  async completeTask(task: Task, aiPrompt: string): Promise<TaskResult> {
    try {
      const prompt = this.buildPrompt(task, aiPrompt);

      const result = await Agent.prompt(prompt, {
        apiKey: this.env.CURSOR_API_KEY,
        model: { id: this.env.CURSOR_MODEL },
        local: { cwd: process.cwd() },
      });

      if (result.status !== "finished") {
        return {
          taskId: task.id,
          platform: task.platform,
          status: "failed",
          error: result.error?.message ?? `Agent finished with status: ${result.status}`,
        };
      }

      await this.submitResult(task, result.result ?? "");

      return {
        taskId: task.id,
        platform: task.platform,
        status: "completed",
        output: result.result,
        completedAt: new Date(),
      };
    } catch (err) {
      return {
        taskId: task.id,
        platform: task.platform,
        status: "failed",
        error: err instanceof Error ? err.message : String(err),
      };
    }
  }

  protected buildPrompt(task: Task, instructions: string): string {
    return [
      `You are completing a task on ${this.name}.`,
      "",
      `Task: ${task.title}`,
      task.description,
      task.url ? `URL: ${task.url}` : "",
      "",
      "Instructions:",
      instructions,
    ]
      .filter(Boolean)
      .join("\n");
  }

  /** Override to push the AI result back to the platform. */
  protected abstract submitResult(task: Task, output: string): Promise<void>;
}
