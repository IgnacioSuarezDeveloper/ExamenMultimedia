import { createServer } from "node:http";
import { readFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import { CanvasError, createCanvas, joinSession } from "@microsoft/copilot-sdk/extension";
import declaration from "./extension.json" with { type: "json" };

const presentationPath = fileURLToPath(new URL("./presentation.html", import.meta.url));
const servers = new Map();
const [canvasDeclaration] = declaration.canvases;

async function startServer() {
    const html = await readFile(presentationPath, "utf8");
    const server = createServer((request, response) => {
        const path = new URL(request.url ?? "/", "http://127.0.0.1").pathname;
        if (request.method !== "GET" || path !== "/") {
            response.writeHead(404);
            response.end("Not found");
            return;
        }

        response.writeHead(200, {
            "Content-Type": "text/html; charset=utf-8",
            "Cache-Control": "no-store",
        });
        response.end(html);
    });

    await new Promise((resolve, reject) => {
        const onListening = () => {
            server.off("error", onError);
            resolve();
        };
        const onError = (error) => {
            server.off("listening", onListening);
            reject(error);
        };

        server.once("listening", onListening);
        server.once("error", onError);
        server.listen(0, "127.0.0.1");
    });

    const address = server.address();
    if (!address || typeof address === "string") {
        server.close();
        throw new Error("The presentation server did not receive a valid local address.");
    }

    return { server, url: `http://127.0.0.1:${address.port}/` };
}

async function openPresentation({ instanceId }) {
    let serverPromise = servers.get(instanceId);
    if (!serverPromise) {
        serverPromise = startServer();
        servers.set(instanceId, serverPromise);
    }

    try {
        const entry = await serverPromise;
        return { title: canvasDeclaration.displayName, url: entry.url };
    } catch (error) {
        if (servers.get(instanceId) === serverPromise) {
            servers.delete(instanceId);
        }
        const message = error instanceof Error ? error.message : String(error);
        throw new CanvasError("presentation_open_failed", message);
    }
}

async function closePresentation({ instanceId }) {
    const serverPromise = servers.get(instanceId);
    if (!serverPromise) {
        return;
    }

    servers.delete(instanceId);
    const { server } = await serverPromise;
    await new Promise((resolve, reject) => {
        server.close((error) => (error ? reject(error) : resolve()));
    });
}

await joinSession({
    canvases: {
        definitions: [
            createCanvas({
                ...canvasDeclaration,
                open: openPresentation,
                onClose: closePresentation,
            }),
        ],
    },
});
