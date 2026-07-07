# auto-tasker

AI-powered task automation for multi-platform gig work — starting with [Outlier](https://outlier.ai) and [Handshake](https://joinhandshake.com).

Uses the [Cursor SDK](https://cursor.com/docs/sdk/typescript) to run agents that complete platform tasks programmatically.

## Quick start

```bash
# Install dependencies
npm install

# Configure environment
cp .env.example .env
# Edit .env — at minimum set CURSOR_API_KEY

# Run (dry-run lists tasks without completing them)
npm run dev -- --dry-run

# Run a specific platform
npm run dev -- --platform=outlier
npm run dev -- --platform=handshake
```

## Project structure

```
src/
├── index.ts              CLI entry point
├── config.ts             Environment validation
├── core/
│   ├── tasker.ts         Orchestrates platforms & AI runs
│   └── types.ts          Shared interfaces
└── platforms/
    ├── base.ts           Shared adapter logic + Cursor agent calls
    ├── outlier/          Outlier adapter (stub)
    └── handshake/        Handshake adapter (stub)
```

## How it works

1. **Platform adapters** log in and fetch pending tasks from each site.
2. **Cursor Agent** receives each task and produces a completion.
3. **Adapters submit** the result back to the platform.

Outlier and Handshake adapters are scaffolded — next step is wiring auth and browser/API integration for each.

## Environment variables

| Variable | Required | Description |
|----------|----------|-------------|
| `CURSOR_API_KEY` | Yes | Cursor API key for agent runs |
| `CURSOR_MODEL` | No | Model ID (default: `composer-2.5`) |
| `OUTLIER_EMAIL` | For Outlier | Platform login |
| `OUTLIER_PASSWORD` | For Outlier | Platform login |
| `HANDSHAKE_EMAIL` | For Handshake | Platform login |
| `HANDSHAKE_PASSWORD` | For Handshake | Platform login |

## License

MIT
