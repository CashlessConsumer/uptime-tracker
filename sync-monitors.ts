/**
 * sync-monitors.ts
 *
 * Reads monitors.json and syncs it into Uptime Kuma's API.
 * Creates monitors that don't exist, updates those that do,
 * and removes monitors no longer in the source of truth.
 *
 * Usage:
 *   KUMA_URL=https://bank-uptime-tracker.fly.dev KUMA_TOKEN=xxx bun run sync-monitors.ts
 *
 * To get a KUMA_TOKEN: go to Settings > API Keys in Uptime Kuma UI, create one.
 */

const KUMA_URL = process.env.KUMA_URL?.replace(/\/+$/, "");
const KUMA_TOKEN = process.env.KUMA_TOKEN;

if (!KUMA_URL || !KUMA_TOKEN) {
  console.error("Usage: KUMA_URL=<url> KUMA_TOKEN=<token> bun run sync-monitors.ts");
  process.exit(1);
}

const MONITORS_FILE = `${import.meta.dir}/monitors.json`;

interface Monitor {
  name: string;
  url: string;
  method: string;
  interval: number;
}

interface KumaMonitor {
  id: number;
  name: string;
  url: string;
  method: string;
  interval: number;
  active: boolean;
}

async function api(path: string, body?: Record<string, unknown>): Promise<unknown> {
  const url = `${KUMA_URL}/api/v1${path}`;
  const res = await fetch(url, {
    method: body ? "POST" : "GET",
    headers: {
      "Content-Type": "application/json",
      "Authorization": `Bearer ${KUMA_TOKEN}`,
    },
    body: body ? JSON.stringify(body) : undefined,
  });
  if (!res.ok) {
    const text = await res.text().catch(() => "");
    throw new Error(`API ${res.status} ${res.statusText}: ${text.slice(0, 200)}`);
  }
  return res.json();
}

async function main() {
  // Read desired monitors
  const desired: Monitor[] = JSON.parse(await Bun.file(MONITORS_FILE).text()).monitors;
  const desiredByName = new Map(desired.map((m) => [m.name, m]));

  // Fetch existing monitors
  const existing = (await api("/monitors")) as { monitors: KumaMonitor[] };
  const existingByName = new Map(existing.monitors.map((m) => [m.name, m]));

  const actions: string[] = [];

  // Create or update
  for (const mon of desired) {
    const existing = existingByName.get(mon.name);
    if (existing) {
      if (
        existing.url !== mon.url ||
        existing.method !== mon.method ||
        existing.interval !== mon.interval
      ) {
        await api(`/monitor/${existing.id}`, {
          ...mon,
          active: true,
        });
        actions.push(`UPDATED ${mon.name}`);
      } else {
        actions.push(`OK     ${mon.name}`);
      }
    } else {
      await api("/monitor", {
        ...mon,
        active: true,
      });
      actions.push(`CREATED ${mon.name}`);
    }
  }

  // Delete monitors no longer in desired list
  for (const mon of existing.monitors) {
    if (!desiredByName.has(mon.name)) {
      await api(`/monitor/${mon.id}`, { delete: true });
      actions.push(`DELETED ${mon.name}`);
    }
  }

  console.log(actions.join("\n"));
  console.log(`\nDone. ${desired.length} desired, ${existing.monitors.length} were existing.`);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
