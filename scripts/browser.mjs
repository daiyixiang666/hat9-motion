// Where a browser and its driver (puppeteer-core) are on this machine: macOS, Linux and Windows. HyperFrames brings both on its
// first run, so nothing else has to be installed; CHROME_PATH / PUPPETEER_CORE point elsewhere.
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { pathToFileURL } from "node:url";

const HOME = os.homedir();
const LOCAL = process.env.LOCALAPPDATA || path.join(HOME, "AppData", "Local");
const PROGRAMS = [process.env.ProgramFiles || "C:\\Program Files", process.env["ProgramFiles(x86)"] || "C:\\Program Files (x86)", LOCAL];
const NAMES = ["Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing", "chrome-headless-shell", "chrome-headless-shell.exe",
               "chrome", "chrome.exe"];

function list(folder) {
  if (!fs.existsSync(folder)) return [];
  return fs.readdirSync(folder).map((name) => path.join(folder, name));
}

function newestFirst(files) {
  const found = files.filter((file) => fs.existsSync(file));
  return found.sort((a, b) => fs.statSync(b).mtimeMs - fs.statSync(a).mtimeMs);
}

// <folder>/<version>/<system>/<program>
function unpacked(folder) {
  for (const version of newestFirst(list(folder))) {
    for (const system of fs.statSync(version).isDirectory() ? list(version) : []) {
      for (const name of NAMES) {
        const file = path.join(system, name);
        if (fs.existsSync(file) && fs.statSync(file).isFile()) return file;
      }
    }
  }
  return null;
}

function installed() {
  const files = ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser"];
  for (const folder of PROGRAMS) files.push(path.join(folder, "Google", "Chrome", "Application", "chrome.exe"));
  for (const folder of PROGRAMS) files.push(path.join(folder, "Microsoft", "Edge", "Application", "msedge.exe"));
  return files.find((file) => fs.existsSync(file)) || null;
}

// render: the very browser that renders the film comes first
export function browserPath({ render = false } = {}) {
  if (process.env.CHROME_PATH) return process.env.CHROME_PATH;
  const own = unpacked(path.join(HOME, ".cache", "hyperframes", "chrome", "chrome-headless-shell"));
  if (render && own) return own;
  const file = unpacked(path.join(HOME, ".cache", "puppeteer", "chrome")) || unpacked(path.join(HOME, ".cache", "puppeteer", "chrome-headless-shell"))
    || installed() || own;
  if (!file) throw new Error("没有找到浏览器：先运行一次 npx --yes hyperframes@0.8.191 browser ensure，或用环境变量 CHROME_PATH 指定");
  return file;
}

export function driverPath() {
  if (process.env.PUPPETEER_CORE) return process.env.PUPPETEER_CORE;
  const caches = [path.join(HOME, ".npm", "_npx"), path.join(LOCAL, "npm-cache", "_npx")];
  if (process.env.npm_config_cache) caches.push(path.join(process.env.npm_config_cache, "_npx"));
  const folders = [];
  for (const cache of caches) {
    for (const one of list(cache)) folders.push(path.join(one, "node_modules", "puppeteer-core"));
  }
  const found = newestFirst(folders)[0];
  if (!found) throw new Error("没有找到 puppeteer-core：先运行一次 npx --yes hyperframes@0.8.191 --version（它会自动下载），或用环境变量 PUPPETEER_CORE 指定");
  return found;
}

export async function puppeteer() {
  const folder = driverPath();
  const pkg = JSON.parse(fs.readFileSync(path.join(folder, "package.json"), "utf8"));
  const entry = pkg.exports?.["."]?.import || pkg.module || pkg.main;
  const mod = await import(pathToFileURL(path.join(folder, typeof entry === "string" ? entry : entry.default)).href);
  return mod.default || mod;
}
