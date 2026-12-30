"""AI Hub. Run:  python ai_hub.py
Chat with Claude, ChatGPT or Gemini using your own API keys, or for free with Ollama."""
import json, os, threading, urllib.error, urllib.request, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = 8040
PAGE = """<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>AI Hub</title>
<style>
*{box-sizing:border-box}[hidden]{display:none!important}
body{font:16px system-ui;margin:0;background:#06081a;color:#eef;display:flex;min-height:100vh}
nav{width:220px;padding:18px;border-right:1px solid #222750;flex-shrink:0}
nav h2{margin:0 0 20px;color:#8b5cff}
main{flex:1;min-width:0;padding:18px;max-width:1100px}
input,select,textarea,button{width:100%;font:inherit;padding:11px;margin-top:8px;border-radius:10px;border:1px solid #2a3060;background:#0d1130;color:#eef}
button{cursor:pointer}
button.on,.go{background:linear-gradient(90deg,#6d28ff,#4f46e5);border:0}
.box{background:#0b0e28;border:1px solid #222750;border-radius:16px;padding:18px;margin-bottom:14px}
.hero{padding:40px;background:radial-gradient(circle at 85% 30%,#3b2bb0,#0b0e28 65%)}
.hero h1{font-size:46px;margin:8px 0;line-height:1.1}
.hero span{background:linear-gradient(90deg,#a855f7,#3b82f6);-webkit-background-clip:text;color:transparent}
.hero button{width:auto;padding:12px 24px}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:14px;margin-bottom:14px}
.cards .box{margin:0}.cards b{display:block;font-size:30px}
svg{width:100%;height:160px}
.msg{white-space:pre-wrap;overflow-wrap:anywhere;background:#151a40;border-radius:10px;padding:10px;margin-top:8px}
a{color:#a78bfa}
@media(max-width:700px){body{display:block}nav{width:auto;border:0}.hero h1{font-size:34px}}
</style>
<nav><h2>▲ AI Hub</h2>
<button data-page="home" class="on">⌂ Dashboard</button>
<button data-page="chat">◈ Chat</button>
<button data-page="settings">⚙ Settings</button></nav>
<main>
<div id="home">
  <div class="box hero">YOUR AI HUB<h1>Power Your AI<br><span>All In One Place</span></h1>
  <p>Pick an AI. Make it yours. Chat.</p><button class="go" id="start">⚡ Get Started →</button></div>
  <div class="cards">
    <div class="box">CPU Usage<b id="cpu">–</b></div><div class="box">RAM Usage<b id="ram">–</b></div>
    <div class="box">Storage<b id="disk">–</b></div><div class="box">Messages sent<b id="count">0</b></div></div>
  <div class="box">CPU while this page is open<svg viewBox="0 0 100 100" preserveAspectRatio="none"><polyline id="line" fill="none" stroke="#8b5cff" stroke-width="2" vector-effect="non-scaling-stroke"/></svg></div>
</div>
<div id="chat" class="box" hidden><h2>Chat</h2>
  <select id="who"><option value="free">Free (on this PC, needs Ollama)</option><option value="claude">Claude</option><option value="openai">ChatGPT</option><option value="gemini">Gemini</option></select>
  <input id="key" type="password" autocomplete="off" placeholder="Paste this AI's API key">
  <p id="where"></p><select id="model"></select>
  <div id="talk"></div>
  <input id="msg" placeholder="Type a message and press Enter">
  <button id="new">New chat</button></div>
<div id="settings" class="box" hidden><h2>Settings</h2>
  <textarea id="how" rows="4" placeholder="Make your own AI: how should it act?"></textarea>
  <button id="forget">Forget all my keys</button></div>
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
  } catch { out.textContent = "The PowerShell window is closed."; }
  busy = false;
};
function show(page) {
  for (const id of ["home", "chat", "settings"]) $(id).hidden = id !== page;
  document.querySelectorAll("nav button").forEach(b => b.classList.toggle("on", b.dataset.page === page));
}
document.querySelectorAll("nav button").forEach(b => b.onclick = () => show(b.dataset.page));
$("start").onclick = () => show("chat");
const points = [];
async function stats() {
  try {
    const d = await ask("/stats", {});
    if (d.error) $("cpu").textContent = d.error;
    else {
      for (const k of ["cpu", "ram", "disk"]) $(k).textContent = d[k] + "%";
      points.push(d.cpu); if (points.length > 40) points.shift();
      $("line").setAttribute("points", points.map((v, i) => `${i * 100 / 39},${100 - v}`).join(" "));
    }
  } catch {}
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
