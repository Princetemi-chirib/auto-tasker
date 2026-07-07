#!/usr/bin/env node
import { loadConfig } from "./config.js";
import { Tasker } from "./core/tasker.js";
import type { PlatformId } from "./core/types.js";

function parseArgs(argv: string[]) {
  const dryRun = argv.includes("--dry-run");
  const platformArg = argv.find((a) => a.startsWith("--platform="));
  const platform = platformArg?.split("=")[1] as PlatformId | undefined;
  const help = argv.includes("--help") || argv.includes("-h");

  return { dryRun, platform, help };
}

async function main() {
  const { dryRun, platform, help } = parseArgs(process.argv.slice(2));

  if (help) {
    console.log(`
auto-tasker — AI automation for multi-platform gig work

Usage:
  npm run dev                  Run all configured platforms
  npm run dev -- --dry-run     List tasks without completing them
  npm run dev -- --platform=outlier
  npm run dev -- --platform=handshake

Environment:
  Copy .env.example → .env and set CURSOR_API_KEY plus platform credentials.
`);
    return;
  }

  const env = loadConfig();
  const tasker = new Tasker(env, platform ? { platforms: [platform] } : {});

  console.log("auto-tasker starting…");
  console.log(`Active platforms: ${tasker.getActivePlatforms().map((p) => p.name).join(", ") || "(none)"}`);

  const results = await tasker.run({ dryRun, platforms: platform ? [platform] : undefined });

  const completed = results.filter((r) => r.status === "completed").length;
  const failed = results.filter((r) => r.status === "failed").length;
  const skipped = results.filter((r) => r.status === "skipped").length;

  console.log(`\nDone — ${completed} completed, ${failed} failed, ${skipped} skipped`);
}

main().catch((err) => {
  console.error(err instanceof Error ? err.message : err);
  process.exit(1);
});
