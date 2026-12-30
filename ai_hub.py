"""AI Hub. Run:  python ai_hub.py
Chat with Claude, ChatGPT or Gemini using your own API keys, or for free with Ollama."""
import json, os, threading, urllib.error, urllib.request, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = 8040
PAGE = """<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>AI Hub</title>
<style>
*{box-sizing:border-box}[hidden]{display:none!important}
body{font:14px system-ui;margin:0;background:#05071a;color:#eef;display:flex;min-height:100vh}
nav{width:240px;padding:16px;border-right:1px solid #1b2048;display:flex;flex-direction:column;gap:6px;flex-shrink:0}
.logo{font-size:19px;font-weight:700;margin-bottom:22px}.logo i{font-style:normal;color:#7c3aed;font-size:34px;float:left;margin-right:10px}.logo small{display:block;font-weight:400;color:#99a;font-size:13px}
button,input,select,textarea{font:inherit;color:#eef;background:#0c102c;border:1px solid #252b5c;border-radius:10px;padding:11px}
button{cursor:pointer}
nav button{background:none;border:0;text-align:left;color:#aab;padding:13px 16px}
nav button.on,.go{background:linear-gradient(90deg,#6d28ff,#3b2f9e);color:#fff;border:0}
.status{margin-top:auto;border:1px solid #1b2048;border-radius:12px;padding:14px}.status b{display:block;color:#34d399;font-size:19px}
main{flex:1;min-width:0;padding:16px}
header{display:flex;justify-content:space-between;align-items:center;gap:12px;margin-bottom:14px}header input{width:min(430px,70%)}
.box{background:#0a0d25;border:1px solid #1d2352;border-radius:14px;padding:18px;margin-bottom:14px}
.hero{position:relative;overflow:hidden;min-height:340px;padding:44px 40px}
.hero>*{position:relative;z-index:1}
.hero small{letter-spacing:4px;color:#8b7bff}
.hero h1{font-size:56px;line-height:1.15;margin:14px 0}
.hero h1 span{background:linear-gradient(90deg,#a855f7,#3b82f6);-webkit-background-clip:text;color:transparent}
.hero button{border-radius:30px;padding:13px 24px;margin:8px 10px 0 0}
.racks{position:absolute!important;z-index:0!important;right:0;top:0;bottom:0;width:55%;display:flex;align-items:flex-end;gap:10px;padding:0 20px 30px;perspective:600px;background:radial-gradient(ellipse at 60% 80%,#3b22c9aa,transparent 70%)}
.racks div{flex:1;border:1px solid #4f46e5;border-radius:4px;transform:rotateY(-25deg);background:repeating-linear-gradient(#0b0f2e 0 9px,#1d4ed8 10px 11px,#0b0f2e 12px 17px);box-shadow:0 0 25px #6d28ff99}
.cards{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-bottom:14px}.cards .box{margin:0}.cards b{display:block;font-size:28px}
.cards svg{width:100%;height:36px}
.two{display:grid;grid-template-columns:5fr 3fr;gap:14px}
#line{vector-effect:non-scaling-stroke}
.chart{width:100%;height:170px;background:repeating-linear-gradient(#232a5a 0 1px,transparent 1px 25%)}
.row{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:11px 0;border-bottom:1px solid #1b2048}.row em{color:#34d399;font-style:normal}
.wide>select,.wide>input,.wide>textarea,.wide>button{width:100%;margin-top:8px}
.msg{white-space:pre-wrap;overflow-wrap:anywhere;background:#151a40;border-radius:10px;padding:10px;margin-top:8px}
a{color:#a78bfa}
@media(max-width:1000px){.cards{grid-template-columns:1fr 1fr}.two{grid-template-columns:1fr}.racks{opacity:.25}}
@media(max-width:700px){body{display:block}nav{width:auto;border:0}.hero h1{font-size:36px}}
</style>
<nav><div class="logo"><i>▲</i>AI Server<small>Control Panel</small></div>
<button data-page="home" class="on">⌂ &nbsp;Dashboard</button>
<button data-page="chat">⬡ &nbsp;AI Models</button>
<button data-page="server">☰ &nbsp;Server Control</button>
<button data-page="home" data-to="perf">▥ &nbsp;Monitoring</button>
<button data-page="users">👥 &nbsp;Users</button>
<button data-page="settings">⚙ &nbsp;Settings</button>
<button data-page="logs">▤ &nbsp;Logs</button>
<button data-page="support">🎧 &nbsp;Support</button>
<div class="status">● Server Status<b id="state">Online</b><span id="up">Uptime: 0 min</span></div></nav>
<main>
<header><input id="search" placeholder="🔍  Search the menu, then press Enter"><span>🔔 &nbsp; 👤 Admin</span></header>
<div id="home">
  <div class="box hero"><div class="racks"><div style="height:35%"></div><div style="height:48%"></div><div style="height:62%"></div><div style="height:90%"></div><div style="height:80%"></div><div style="height:68%"></div></div>
    <small>NEXT-GEN AI SERVER</small><h1>Power Your AI<br><span>Without Limits</span></h1>
    <p>Deploy. Manage. Scale. — All in one place.</p>
    <button class="go" id="start">⚡ Get Started →</button><button id="docs">📖 View Docs</button></div>
  <div class="cards">
    <div class="box">CPU Usage<b id="cpu">–</b><svg viewBox="0 0 100 100" preserveAspectRatio="none"><polyline data-spark="cpu" fill="none" stroke="#3b82f6" stroke-width="5"/></svg></div>
    <div class="box">RAM Usage<b id="ram">–</b><svg viewBox="0 0 100 100" preserveAspectRatio="none"><polyline data-spark="ram" fill="none" stroke="#8b5cf6" stroke-width="5"/></svg></div>
    <div class="box">Storage<b id="disk">–</b><svg viewBox="0 0 100 100" preserveAspectRatio="none"><polyline data-spark="disk" fill="none" stroke="#14b8a6" stroke-width="5"/></svg></div>
    <div class="box">Messages Sent<b id="count">0</b><span style="color:#d946ef">this visit</span></div></div>
  <div class="two">
    <div class="box" id="perf">▥ Server Performance (CPU, live)<br><br><svg class="chart" viewBox="0 0 100 100" preserveAspectRatio="none"><polyline id="line" fill="none" stroke="#8b5cff" stroke-width="3"/></svg></div>
    <div class="box">⬡ AI Models
      <div class="row">Free (Ollama)<button data-ai="free">Manage</button></div>
      <div class="row">Claude<button data-ai="claude">Manage</button></div>
      <div class="row">ChatGPT<button data-ai="openai">Manage</button></div>
      <div class="row">Gemini<button data-ai="gemini">Manage</button></div></div></div>
</div>
<div id="chat" class="box wide" hidden><h2>AI Models</h2>
  <select id="who"><option value="free">Free (on this PC, needs Ollama)</option><option value="claude">Claude</option><option value="openai">ChatGPT</option><option value="gemini">Gemini</option></select>
  <input id="key" type="password" autocomplete="off" placeholder="Paste this AI's API key">
  <p id="where"></p><select id="model"></select>
  <div id="talk"></div>
  <input id="msg" placeholder="Type a message and press Enter">
  <button id="new">New chat</button></div>
<div id="settings" class="box wide" hidden><h2>Settings</h2>
  <textarea id="how" rows="4" placeholder="Make your own AI: how should it act?"></textarea>
  <button id="forget">Forget all my keys</button></div>
<div id="server" class="box" hidden><h2>Server Control</h2><p>The hub is running on this PC. To stop it, click the CMD window and press Ctrl+C.</p></div>
<div id="users" class="box" hidden><h2>Users</h2><p>Admin (you). This hub only opens on this PC.</p></div>
<div id="logs" class="box" hidden><h2>Logs</h2><div id="log"></div></div>
<div id="support" class="box" hidden><h2>Support and Docs</h2><p>Free chat: open Ollama, then pick Free under AI Models.</p><p>Other AIs: pick one and paste your own API key. Never share it.</p></div>
</main>
<script>
const $ = id => document.getElementById(id);
const sites = {claude: "https://platform.claude.com", openai: "https://platform.openai.com/api-keys", gemini: "https://aistudio.google.com/apikey"};
let history = [], busy = false;
const read = k => { try { return localStorage.getItem(k) || ""; } catch { return ""; } };
const save = (k, v) => { try { localStorage.setItem(k, v); } catch {} };
const ask = (path, body) => fetch(path, {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(body)}).then(r => r.json());
function bubble(text) { const d = document.createElement("div"); d.className = "msg"; d.textContent = text; $("talk").append(d); return d; }
function clear() { history = []; $("talk").replaceChildren(); }
async function models() {
  const who = $("who").value, key = $("key").value.trim();
  $("model").replaceChildren();
  $("key").hidden = who === "free";
  $("where").replaceChildren();
  if (sites[who]) { const a = document.createElement("a"); a.href = sites[who]; a.target = "_blank"; a.textContent = "Get a key (adults only)"; $("where").append(a); }
  if (who !== "free" && !key) return;
  const d = await ask("/models", {who, key});
  if (who !== $("who").value) return;
  if (d.error) return void bubble(d.error);
  $("model").replaceChildren(...d.models.map(m => new Option(m, m)));
}
$("who").onchange = () => { $("key").value = read($("who").value); clear(); models(); };
$("key").onchange = () => { save($("who").value, $("key").value.trim()); models(); };
$("how").value = read("how");
$("how").onchange = () => save("how", $("how").value);
$("forget").onclick = () => { for (const k in sites) save(k, ""); $("key").value = ""; models(); };
$("new").onclick = () => { if (!busy) clear(); };
$("msg").onkeydown = async e => {
  const text = $("msg").value.trim();
  if (e.key !== "Enter" || !text || busy) return;
  if (!$("model").value) return void bubble("Add your key first (or open Ollama and pick Free again).");
  busy = true; $("msg").value = "";
  $("count").textContent = +$("count").textContent + 1;
  bubble("You: " + text);
  const out = bubble("Thinking...");
  const messages = [...history.slice(-10), {role: "user", content: text}];
  try {
    const d = await ask("/chat", {who: $("who").value, key: $("key").value.trim(), model: $("model").value, how: $("how").value, messages});
    out.textContent = "AI: " + (d.reply || d.error);
    if (d.reply) history = [...messages, {role: "assistant", content: d.reply}];
  } catch { out.textContent = "The CMD window is closed."; }
  busy = false;
};
const pages = ["home", "chat", "settings", "server", "users", "logs", "support"];
function log(text) { const d = document.createElement("div"); d.className = "row"; d.textContent = new Date().toLocaleTimeString() + "  " + text; $("log").prepend(d); }
function show(page, from) {
  for (const id of pages) $(id).hidden = id !== page;
  document.querySelectorAll("nav button").forEach(b => b.classList.toggle("on", from ? b === from : b.dataset.page === page && !b.dataset.to));
  log("Opened " + (from ? from.textContent.trim() : page));
}
document.querySelectorAll("nav button").forEach(b => b.onclick = () => { show(b.dataset.page, b); if (b.dataset.to) $(b.dataset.to).scrollIntoView({behavior: "smooth"}); });
$("start").onclick = () => show("chat");
$("docs").onclick = () => show("support");
document.querySelectorAll("[data-ai]").forEach(b => b.onclick = () => { $("who").value = b.dataset.ai; $("who").onchange(); show("chat"); });
$("search").onkeydown = e => {
  const q = $("search").value.trim().toLowerCase();
  if (e.key !== "Enter" || !q) return;
  const found = [...document.querySelectorAll("nav button")].find(b => b.textContent.toLowerCase().includes(q));
  if (found) { found.click(); $("search").value = ""; }
};
const started = Date.now(), seen = {cpu: [], ram: [], disk: []};
const draw = list => list.map((v, i) => `${i * 100 / 39},${100 - v}`).join(" ");
async function stats() {
  try {
    const d = await ask("/stats", {});
    $("state").textContent = "Online";
    $("up").textContent = "Uptime: " + Math.floor((Date.now() - started) / 60000) + " min";
    if (d.error) $("cpu").textContent = d.error;
    else {
      for (const k of ["cpu", "ram", "disk"]) $(k).textContent = d[k] + "%";
      for (const k in seen) {
        seen[k].push(d[k]); if (seen[k].length > 40) seen[k].shift();
        document.querySelector(`[data-spark="${k}"]`).setAttribute("points", draw(seen[k]));
      }
      $("line").setAttribute("points", draw(seen.cpu));
    }
  } catch { $("state").textContent = "Offline"; }
  setTimeout(stats, 3000);
}
stats();
models();
</script>"""


def web(url, headers, body=None):
    req = urllib.request.Request(url, None if body is None else json.dumps(body).encode(),
                                 {"Content-Type": "application/json", **headers})
    with urllib.request.urlopen(req, timeout=600) as r:
        return json.load(r)


def service(who, key):
    if who == "claude":
        return "https://api.anthropic.com/v1", {"x-api-key": key, "anthropic-version": "2023-06-01"}
    if who == "openai":
        return "https://api.openai.com/v1", {"Authorization": "Bearer " + key}
    return "https://generativelanguage.googleapis.com/v1beta/openai", {"Authorization": "Bearer " + key}


def models(data):
    if data["who"] == "free":
        return {"models": [m["name"] for m in web("http://127.0.0.1:11434/api/tags", {})["models"]]}
    base, headers = service(data["who"], data["key"])
    names = [m["id"].removeprefix("models/") for m in web(base + "/models", headers)["data"]]
    word = {"claude": "claude", "openai": "gpt", "gemini": "gemini"}[data["who"]]
    return {"models": [n for n in names if word in n]}


def chat(data):
    who, how, messages = data["who"], data["how"].strip() or "You are a helpful assistant. Use simple words.", data["messages"]
    if who == "claude":
        base, headers = service(who, data["key"])
        out = web(base + "/messages", headers, {"model": data["model"], "max_tokens": 2000, "system": how, "messages": messages})
        return {"reply": "".join(b.get("text", "") for b in out["content"])}
    messages = [{"role": "system", "content": how}] + messages
    if who == "free":
        out = web("http://127.0.0.1:11434/api/chat", {}, {"model": data["model"], "messages": messages, "stream": False})
        return {"reply": out["message"]["content"]}
    base, headers = service(who, data["key"])
    out = web(base + "/chat/completions", headers, {"model": data["model"], "messages": messages})
    return {"reply": out["choices"][0]["message"]["content"]}


def stats(data):
    try:
        import psutil
    except ImportError:
        return {"error": "install psutil"}
    return {"cpu": psutil.cpu_percent(), "ram": psutil.virtual_memory().percent,
            "disk": psutil.disk_usage(os.path.abspath(os.sep)).percent}


class Hub(BaseHTTPRequestHandler):
    def send(self, text, kind):
        self.send_response(200)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.end_headers()
        self.wfile.write(text.encode())

    def ours(self):
        return self.headers.get("Host") in (f"localhost:{PORT}", f"127.0.0.1:{PORT}")

    def do_GET(self):
        if self.ours():
            self.send(PAGE, "text/html")

    def do_POST(self):
        if not self.ours() or self.headers.get("Content-Type") != "application/json":
            return
        data = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
        try:
            out = {"/models": models, "/chat": chat, "/stats": stats}[self.path](data)
        except urllib.error.HTTPError as error:
            out = {"error": f"It didn't work (error {error.code}). Check the key, its credit, or try another model."}
        except Exception:
            out = {"error": "Can't connect. For Free, open Ollama. Otherwise check your internet."}
        self.send(json.dumps(out), "application/json")


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Hub)
    print(f"AI Hub is on at http://localhost:{PORT} - keep this window open.")
    threading.Timer(1, webbrowser.open, [f"http://localhost:{PORT}"]).start()
    server.serve_forever()
