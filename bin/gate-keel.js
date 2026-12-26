#!/usr/bin/env node
"use strict";

const { spawnSync } = require("child_process");
const fs = require("fs");
const path = require("path");

const ROOT = path.resolve(__dirname, "..");
const INSTALLER = path.join(ROOT, "scripts", "harness_install.py");
const VERSION_FILE = path.join(ROOT, "VERSION");

function usage() {
  return [
    "Gate-Keel",
    "",
    "Usage:",
    "  gate-keel init [installer options]",
    "  gate-keel rollback [--home <dir>]",
    "  gate-keel uninstall [--home <dir>] [--remove-skills --yes]",
    "  gate-keel --version",
    "  gate-keel --help",
    "",
    "init wraps scripts/harness_install.py. It does not replace the installer.",
    "Default install writes to the current user account. Preview with --dry-run.",
    "Do not use the real user profile as a test destination.",
  ].join("\n");
}

function readVersion() {
  return fs.readFileSync(VERSION_FILE, "utf8").trim();
}

function findPython() {
  const candidates = process.platform === "win32" ? ["python", "python3"] : ["python3", "python"];
  for (const candidate of candidates) {
    const probe = spawnSync(candidate, ["-c", "import sys; raise SystemExit(0 if sys.version_info >= (3, 8) else 1)"], {
      encoding: "utf8",
    });
    if (probe.status === 0) {
      return candidate;
    }
  }
  return null;
}

function runInstaller(args) {
  const python = findPython();
  if (!python) {
    console.error("Install Python 3 first.");
    return 1;
  }
  const result = spawnSync(python, [INSTALLER, ...args], {
    stdio: "inherit",
    cwd: ROOT,
  });
  if (result.error) {
    console.error(result.error.message);
    return 1;
  }
  return result.status === null ? 1 : result.status;
}

function main(argv) {
  if (argv.length === 0 || argv[0] === "--help" || argv[0] === "-h" || argv[0] === "help") {
    console.log(usage());
    return 0;
  }
  if (argv[0] === "--version" || argv[0] === "-v") {
    console.log(readVersion());
    return 0;
  }

  const command = argv[0];
  const rest = argv.slice(1);
  if (command === "init") {
    return runInstaller(rest);
  }
  if (command === "rollback") {
    return runInstaller(["--rollback", ...rest]);
  }
  if (command === "uninstall") {
    return runInstaller(["--uninstall", ...rest]);
  }

  console.error("unknown command: " + command);
  console.error(usage());
  return 2;
}

process.exit(main(process.argv.slice(2)));
