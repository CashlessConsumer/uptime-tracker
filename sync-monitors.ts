/**
 * sync-monitors.ts
 *
 * Reads monitors.json and syncs it into Uptime Kuma's API via Socket.io.
 * Creates monitors that don't exist, updates those that do,
 * and removes monitors no longer in the source of truth.
 *
 * Usage:
 *   KUMA_URL=https://bank-uptime-tracker.fly.dev KUMA_USER=admin KUMA_PASSWORD=cashless@2024 bun run sync-monitors.ts
 */

import { io } from "socket.io-client";

const KUMA_URL = process.env.KUMA_URL?.replace(/\/+$/, "");
const KUMA_USER = process.env.KUMA_USER || "admin";
const KUMA_PASSWORD = process.env.KUMA_PASSWORD || "cashless@2024";

if (!KUMA_URL) {
  console.error("Usage: KUMA_URL=<url> bun run sync-monitors.ts");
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

function socketCall(socket: any, event: string, data?: any): Promise<any> {
  return new Promise((resolve, reject) => {
    const timeout = setTimeout(() => reject(new Error(`Timeout on "${event}"`)), 30000);
    socket.emit(event, data, (response: any) => {
      clearTimeout(timeout);
      if (response && response.ok === false) {
        reject(new Error(response.msg || `Error on "${event}"`));
      } else {
        resolve(response);
      }
    });
  });
}

async function main() {
  // Read desired monitors
  const desired: Monitor[] = JSON.parse(await Bun.file(MONITORS_FILE).text()).monitors;
  const desiredByName = new Map(desired.map((m) => [m.name, m]));

  console.log(`Connecting to ${KUMA_URL}...`);

  const socket = io(KUMA_URL, {
    transports: ["polling", "websocket"],
    reconnection: false,
    timeout: 15000,
  });

  await new Promise<void>((resolve, reject) => {
    socket.on("connect", resolve);
    socket.on("connect_error", (err: Error) => reject(err));
    setTimeout(() => reject(new Error("Connection timeout")), 15000);
  });

  console.log("Connected. Logging in...");

  // Login with API token
  await socketCall(socket, "login", { username: KUMA_USER, password: KUMA_PASSWORD });

  console.log("Logged in. Waiting for monitor list...");

  // Uptime Kuma pushes the monitor list automatically after login via "monitorList" event
  const existingMonitors: KumaMonitor[] = await new Promise((resolve, reject) => {
    const timeout = setTimeout(() => reject(new Error("Timeout waiting for monitorList")), 30000);
    socket.on("monitorList", (data: Record<string, KumaMonitor>) => {
      clearTimeout(timeout);
      resolve(Object.values(data));
    });
  });

  const existingByName = new Map(existingMonitors.map((m) => [m.name, m]));

  const actions: string[] = [];

  // Create or update monitors
  for (const mon of desired) {
    const existing = existingByName.get(mon.name);
    if (existing) {
      if (
        existing.url !== mon.url ||
        existing.method !== mon.method ||
        existing.interval !== mon.interval
      ) {
        const updateData = {
          ...mon,
          id: existing.id,
          active: true,
        };
        await socketCall(socket, "editMonitor", updateData);
        actions.push(`UPDATED ${mon.name}`);
      } else {
        actions.push(`OK     ${mon.name}`);
      }
    } else {
      await socketCall(socket, "add", {
        ...mon,
        active: true,
        type: "http",
        accepted_statuscodes: ["200", "201", "301", "302", "304", "307", "308"],
      });
      actions.push(`CREATED ${mon.name}`);
    }
  }

  // Delete monitors no longer in desired list
  for (const mon of existingMonitors) {
    if (!desiredByName.has(mon.name)) {
      await socketCall(socket, "deleteMonitor", mon.id);
      actions.push(`DELETED ${mon.name}`);
    }
  }

  socket.close();

  console.log(actions.join("\n"));
  console.log(`\nDone. ${desired.length} desired, ${existingMonitors.length} were existing.`);
}

main().catch((err) => {
  console.error("Fatal:", err);
  process.exit(1);
});
