"use strict";

const http = require("node:http");

function createServer() {
  return http.createServer((req, res) => {
    res.setHeader("Content-Type", "application/json");
    if (req.url === "/healthz") {
      res.writeHead(200);
      res.end(JSON.stringify({ status: "ok" }));
      return;
    }
    if (req.url === "/ready") {
      res.writeHead(200);
      res.end(JSON.stringify({ status: "ready" }));
      return;
    }
    if (req.url === "/") {
      res.writeHead(200);
      res.end(JSON.stringify({ service: "cloud-platform", version: "1.0.0" }));
      return;
    }
    res.writeHead(404);
    res.end(JSON.stringify({ error: "not_found" }));
  });
}

if (require.main === module) {
  const port = Number(process.env.PORT || 8080);
  const server = createServer();
  server.listen(port, "0.0.0.0", () => {
    console.log(`cloud-platform listening on port ${port}`);
  });
  process.on("SIGTERM", () => server.close(() => process.exit(0)));
}

module.exports = { createServer };
