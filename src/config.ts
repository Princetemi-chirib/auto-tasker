import "dotenv/config";
import { z } from "zod";

const envSchema = z.object({
  CURSOR_API_KEY: z.string().min(1, "CURSOR_API_KEY is required"),
  CURSOR_MODEL: z.string().default("composer-2.5"),
  OUTLIER_EMAIL: z.string().optional(),
  OUTLIER_PASSWORD: z.string().optional(),
  HANDSHAKE_EMAIL: z.string().optional(),
  HANDSHAKE_PASSWORD: z.string().optional(),
});

export type Env = z.infer<typeof envSchema>;

export function loadConfig(): Env {
  const result = envSchema.safeParse(process.env);
  if (!result.success) {
    const issues = result.error.issues.map((i) => `  - ${i.path.join(".")}: ${i.message}`);
    throw new Error(`Invalid configuration:\n${issues.join("\n")}`);
  }
  return result.data;
}

export function isPlatformConfigured(platform: "outlier" | "handshake", env: Env): boolean {
  switch (platform) {
    case "outlier":
      return Boolean(env.OUTLIER_EMAIL && env.OUTLIER_PASSWORD);
    case "handshake":
      return Boolean(env.HANDSHAKE_EMAIL && env.HANDSHAKE_PASSWORD);
  }
}
