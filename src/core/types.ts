export type PlatformId = "outlier" | "handshake";

export type TaskStatus = "pending" | "running" | "completed" | "failed" | "skipped";

export interface Task {
  id: string;
  platform: PlatformId;
  title: string;
  description: string;
  url?: string;
  metadata?: Record<string, unknown>;
}

export interface TaskResult {
  taskId: string;
  platform: PlatformId;
  status: TaskStatus;
  output?: string;
  error?: string;
  completedAt?: Date;
}

export interface PlatformAdapter {
  readonly id: PlatformId;
  readonly name: string;
  isConfigured(): boolean;
  fetchTasks(): Promise<Task[]>;
  completeTask(task: Task, aiPrompt: string): Promise<TaskResult>;
}

export interface TaskerOptions {
  platforms?: PlatformId[];
  dryRun?: boolean;
}
