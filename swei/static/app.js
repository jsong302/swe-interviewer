import {create} from "./editor.js";

let key = location.hash.slice(1) || sessionStorage.getItem("swei") || "";
if (key.startsWith("once.")) { // an address that works one time, exchanged for the real key
  const r = await fetch("/api/enter", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({once: key})}).catch(() => null);
  key = r?.ok ? (await r.json()).key : sessionStorage.getItem("swei") || "";
  history.replaceState(null, "", "#" + key);
}
sessionStorage.setItem("swei", key);
const app = document.getElementById("app");
const NAMES = {java: "Java", python: "Python", cpp: "C++"};
const ABOUT = {live: "One problem in three stages, with an interviewer.", test: "Two problems, a clock and nobody to ask.", review: "Fix a bug, then review a change.", design: "Talk through a design and keep notes.", assist: "Direct an AI assistant through three tasks in a small codebase.", language: "Six short questions: explain, predict what a program prints, and write a function.", talk: "Four open questions about building software, with follow-ups. No code."};
const noCode = round => round === "design" || round === "talk", many = round => round === "language" || round === "talk";

const OFFLINE = {
  live: "You can still do this round: hidden tests, hints and follow-up questions written in advance. You review the talking part yourself.",
  test: "This round does not need one.",
  review: "You can still do this round. You review your comments yourself against the planted problems.",
  design: "You can still do this round with questions written in advance. You review it yourself against the model answer.",
  assist: "You can still do the three tasks by hand, without the assistant. You review the rest yourself.",
  language: "You can still do this round. Your code and your predictions are checked, and you review your explanations yourself.",
  talk: "You can still do this round with follow-up questions written in advance. You review it yourself against the model answers.",
};

const ICONS = {live: "M9 7l-5 5 5 5M15 7l5 5-5 5", test: "M12 5a8 8 0 1 0 0 16 8 8 0 0 0 0-16M12 9v4l3 2M9 2h6", review: "M10 4a6 6 0 1 0 0 12 6 6 0 0 0 0-12M15 15l6 6M8 10l2 2 3-4", design: "M4 3h6v6H4zM14 15h6v6h-6zM7 9v9h7", assist: "M12 3l2 7 7 2-7 2-2 7-2-7-7-2 7-2z", language: "M4 5h16v11H10l-5 4v-4H4zM9 9h6M9 12h4", talk: "M3 4h12v8H8l-3 3v-3H3zM18 9h3v8h-2v3l-3-3h-5v-2"};
const icon = round => { const e = h("span", {}); e.innerHTML = `<svg class="icon" viewBox="0 0 24 24" aria-hidden="true"><path d="${ICONS[round]}"/></svg>`; return e.firstChild; };

// Small helpers -----------------------------------------------------------------------------
function h(tag, props, ...kids) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(props || {})) {
    if (v == null || v === false) continue;
    if (k.startsWith("on")) e.addEventListener(k.slice(2), v);
    else if (k === "class") e.className = v;
    else if (k in e && k !== "list" && typeof v !== "string") e[k] = v;
    else e.setAttribute(k, v === true ? "" : v);
  }
  e.append(...kids.flat(9).filter(x => x != null && x !== false && x !== ""));
  return e;
}
const btn = (text, onclick, cls, more) => h("button", {type: "button", class: cls, onclick, ...more}, text);

let leaving = false; // requests made now must outlive the page
// Kept over a reload, but not copied when the browser duplicates the tab.
const TAB = sessionStorage.getItem("swei-tab") || crypto.randomUUID();
sessionStorage.removeItem("swei-tab");
/** Keeps what is half typed in a box over a reload, and says so when a text is longer than what is used. */
function cap(t, most) {
  t.addEventListener("input", () => { if (t.value.length > most) { t.value = t.value.slice(0, most); toast(`Only the first ${most.toLocaleString("en-US")} characters fit here.`); t.dispatchEvent(new Event("input")); } });
}
function hold(name, t, most) {
  const id = `swei-${name}`;
  if (!t.value) t.value = sessionStorage.getItem(id) || "";
  cap(t, most);
  t.addEventListener("input", () => {
    t.value ? sessionStorage.setItem(id, t.value) : sessionStorage.removeItem(id);
  });
  return t;
}
const forget = name => sessionStorage.removeItem(`swei-${name}`);
/** Redraws a part of the page without losing the keyboard's place in it. */
const mark = e => e && e !== document.body && !/^(TEXTAREA|INPUT|SELECT)$/.test(e.tagName) && `${e.tagName}${e.getAttribute("role")}${e.getAttribute("aria-label") || (e.querySelector("b") || e).textContent}`;
function redraw(part, draw) {
  const was = part.contains(document.activeElement) && mark(document.activeElement);
  draw();
  if (was && !part.contains(document.activeElement)) [...part.querySelectorAll("button, summary, a")].find(e => mark(e) === was)?.focus({preventScroll: true});
}
addEventListener("keydown", e => {
  const step = {ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1}[e.key], group = step && e.target.closest?.("[role=radiogroup], [role=tablist]");
  if (!group) return;
  const all = [...group.querySelectorAll("button:enabled")];
  e.preventDefault(); all[(all.indexOf(e.target) + step + all.length) % all.length]?.focus();
});

async function call(path, body, signal) {
  let r;
  try {
    const sent = body && JSON.stringify(body);
    r = await fetch(path, {signal, keepalive: leaving && !!sent, method: body ? "POST" : "GET", headers: {"X-Swei-Key": key, ...(body && {"Content-Type": "application/json"})}, body: sent});
  } catch (e) {
    if (e.name === "AbortError") throw e;
    throw Object.assign(new Error("The program behind this page has stopped. Start it again from your agent and use the new address."), {gone: true});
  }
  const d = await r.json();
  if (!r.ok) throw new Error(d.error || "Something went wrong.");
  return d;
}
let toastTimer;
function toast(e) {
  if (e.name === "AbortError") return;
  const t = document.getElementById("toast");
  t.textContent = e.message || e; t.className = "on";
  clearTimeout(toastTimer); toastTimer = setTimeout(() => t.className = "", 5000);
}
const tryTo = fn => async (...a) => { try { return await fn(...a); } catch (e) { toast(e); } };

function confirmBox(text, yes) {
  const d = document.getElementById("ask");
  return new Promise(res => {
    d.replaceChildren(h("p", {}, text), h("div", {class: "below"}, btn("Go back", () => d.close("")), btn(yes, () => d.close("yes"), "go")));
    d.onclose = () => res(d.returnValue === "yes");
    d.returnValue = ""; d.showModal();
  });
}
// `code`, **bold**, paragraphs, lists, headings and fenced code. Built as nodes, so text stays text.
function inline(s) {
  return s.split(/(`[^`]+`|\*\*[^*]+\*\*|\*[^*\s](?:[^*\n]*[^*\s])?\*)/).map(x => /^\*[^*]+\*$/.test(x) ? h("em", {}, x.slice(1, -1)) : x.length > 2 && x[0] === "`" ? h("code", {}, x.slice(1, -1)) : x.startsWith("**") && x.length > 4 ? h("b", {}, inline(x.slice(2, -2))) : x);
}
function rich(text) {
  return text.split(/(```[\s\S]*?```)/).flatMap(part => {
    if (part.startsWith("```")) return [h("pre", {}, part.replace(/^```\w*\n?/, "").replace(/\n?```$/, ""))];
    return part.split(/\n\s*\n/).filter(x => x.trim()).flatMap(b => {
      const rows = b.trim().split("\n");
      if (rows.length > 2 && rows.every(x => x.startsWith("|")) && /^[|\s:-]+$/.test(rows[1])) {
        const cells = x => x.replace(/^\||\|\s*$/g, "").split("|").map(c => inline(c.trim()));
        return [h("table", {}, h("tr", {}, cells(rows[0]).map(c => h("th", {}, c))), rows.slice(2).map(x => h("tr", {}, cells(x).map(c => h("td", {}, c)))))];
      }
      const out = []; let list = null, para = [];
      const flush = () => { if (para.length) out.push(h("p", {}, inline(para.join(" ")))); para = []; };
      for (const line of b.trim().split("\n")) {
        const li = line.match(/^\s*(?:[-*]|(\d+)\.)\s+(.*)/), hd = line.match(/^#+\s+(.*)/);
        if (hd) { flush(); list = null; out.push(h("h3", {}, inline(hd[1]))); }
        else if (li) { flush(); if (!list) out.push(list = h(li[1] ? "ol" : "ul", {})); list.append(h("li", {}, inline(li[2]))); }
        else if (list && /^\s+/.test(line)) list.lastChild.append(" ", ...inline(line.trim()));
        else { list = null; para.push(line.trim()); }
      }
      flush(); return out;
    });
  });
}
function seg(label, options, value, onpick) {
  return h("div", {class: "seg", role: "radiogroup", "aria-label": label}, options.map(([k, text, off]) =>
    h("button", {type: "button", role: "radio", "aria-checked": String(k === value), disabled: !!off, onclick: () => onpick(k)}, text)));
}
const ago = t => { const d = Math.floor((Date.now() / 1000 - t) / 86400); return d < 1 ? "today" : d === 1 ? "yesterday" : `${d} days ago`; };
const WORDS = {python: {true: "True", false: "False", null: "None"}, cpp: {null: "std::nullopt"}};
const lit = x => { const s = JSON.stringify(x ?? null); return s.replace(/"(?:[^"\\]|\\.)*"|true|false|null|[,:]/g, m => WORDS[v.language]?.[m] ?? (m === "," || m === ":" ? `${m} ` : m)); };
const mmss = s => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, "0")}`;
const show = (...kids) => redraw(app, () => app.replaceChildren(...kids.flat().filter(Boolean)));

// Start screen ------------------------------------------------------------------------------
let home, set = {round: "live", language: "", how: "auto", topic: "", minutes: null, problems: []};
let loop = null; // stops the long poll of the screen we left
function leave() { loop?.abort(); loop = null; clearInterval(clockTimer); dropEditors(); ui = null; }

function dropEditors() { for (const e of new Set([editor, ui?.reader, ...Object.values(ui?.editors || {})])) e?.destroy(); editor = null; if (ui) ui.editors = ui.reader = null; }

async function goHome(first) {
  leave(); checked = null;
  home = await call("/api/home");
  paint(home.settings.theme || ""); // the page may have been served just before the choice was saved
  if (home.live || first === true && home.reviewing) return openSession(home.live || home.reviewing);
  const was = first === true && sessionStorage.getItem("swei-live"); // open here before the program was started again
  if (was && home.recent.some(x => x.id === was && x.result === "Unfinished")) return openSession(was);
  if (home.job) return home.job.kind === "search" ? findScreen(home.job) : prepareScreen(home.job); // the page was reloaded
  set.language ||= home.settings.language || "java";
  if (set.language !== "python" && !home[set.language]) set.language = "python";
  if (home.question) {
    if (!draft.text.trim() || draft.text === home.question || await confirmBox("Your agent sent a question. It would replace the one you were writing.", "Replace mine")) { draft.text = home.question; sessionStorage.setItem("swei-pasted", draft.text); }
    else toast("Yours was kept. Ask your agent to send its question again when you want it.");
    await call("/api/question", {text: ""}); return pasteScreen();
  }
  draw();
}
async function begin(more = {}) {
  const off = [...document.querySelectorAll("main button:enabled")], slow = setTimeout(() => toast(noCode(more.round || set.round) ? "Getting the questions ready." : "Getting the tests ready."), 700);
  off.forEach(b => { b.disabled = true; }); // one press starts one interview
  let v;
  try { v = await call("/api/start", {round: set.round, language: set.language, minutes: set.minutes, problems: set.problems, tab: TAB, ...more}); }
  catch (e) { off.forEach(b => { b.disabled = false; }); throw e; }
  finally { clearTimeout(slow); }
  set.problems = []; set.minutes = null;
  enter(v);
}
async function openSession(id) { leave(); enter(await call("/api/open", {id, tab: TAB})); }

// Whether the agent answers, found out before an interview and not in the middle of one.
let checked = null;
const checkNote = h("div", {role: "status"});
async function checkAgent() {
  const mine = checked = {key: home.agent.key};
  checkNote.replaceChildren();
  const {trouble} = await call("/api/check", {}).catch(e => ({trouble: e.message || "The program did not answer."}));
  if (checked !== mine) return false; // another agent was chosen, or the page moved on
  if (trouble && !checkNote.isConnected) toast(trouble); // an interview was started before the answer came
  if (trouble) checkNote.replaceChildren(h("div", {class: "warn", style: "margin-top:18px"}, h("p", {}, trouble),
    h("p", {}, "Until it answers, an interview uses questions written in advance."), h("div", {class: "below"}, btn("Check again", async () => { checkNote.replaceChildren(h("p", {class: "mut", style: "margin-top:18px"}, "Checking…")); if (await checkAgent()) toast(`${home.agent.label} is ready.`); }))));
  return !trouble;
}
function addAgent() {
  const d = document.getElementById("ask");
  d.replaceChildren(h("h2", {}, "Add an agent"), h("p", {}, "The interviewer uses the terminal command of an agent, with your own account. Run these in a terminal, then look again."),
    ...home.agents.filter(a => !a.there).map(a => h("div", {class: "add"}, h("h3", {}, a.label), h("p", {class: "mut"}, "The command ", h("code", {}, a.command), " was not found."), h("pre", {class: "ex"}, `${a.install}\n${a.signIn}`))),
    h("div", {class: "below"}, btn("Close", () => d.close("")), btn("Look again", tryTo(async () => {
      const before = home.agents.filter(a => a.there).length; again(await call("/api/home")); d.close("");
      toast(home.agents.filter(a => a.there).length > before ? "Found. Choose it at the top." : `Nothing new was found. If the command works in a new terminal, run ${/Win/.test(navigator.userAgent) ? "py" : "python3"} run.py stop and open this again.`);
    }), "go")));
  d.onclose = null; d.showModal();
}

// The two pages outside an interview: practise, and the question bank.
let place = "home";
const top = here => h("header", {}, h("b", {}, "Mock interview"),
    h("nav", {class: "pages", "aria-label": "Pages"}, [["home", "Practise"], ["bank", "Question bank"]].map(([k, name]) => btn(name, () => { place = k; draw(); app.scrollTop = 0; }, "", {"aria-current": k === here ? "page" : null}))),
      h("div", {class: "r"}, themes(), h("label", {class: "mut", for: "agent"}, "Agent"),
        home.agents.some(a => a.there) && home.agent?.key !== "custom" ? h("select", {id: "agent", "aria-label": "Agent", onchange: tryTo(async e => { again(await call("/api/agent", {key: e.target.value})); })}, home.agents.map(a => h("option", {value: a.key, selected: a.key === home.agent?.key, disabled: !a.there}, a.there ? a.label : `${a.label} (not found)`)))
          : h("span", {}, home.agent ? `${home.agent.label} (unverified)` : "None found"),
        home.agent?.key !== "custom" && home.agents.some(a => !a.there) && btn("Add an agent", addAgent)));

const languages = busy => Object.entries(NAMES).map(([k, name]) => [k, name, busy || k !== "python" && !home[k]]);
const keep = o => call("/api/settings", o).catch(toast); // in the program's folder, because its address changes when it starts again
const paint = t => { home.settings.theme = t; t ? document.documentElement.dataset.theme = t : delete document.documentElement.dataset.theme; };
const themes = () => h("select", {"aria-label": "Colours", onchange: e => { const t = e.target.value; paint(t); keep({theme: t}); }},
  [["", "Automatic colours"], ["light", "Light"], ["dark", "Dark"]].map(([k, text]) => h("option", {value: k, selected: k === (home.settings.theme || "")}, text)));
const draw = () => place === "bank" ? drawBank() : drawHome();
const again = h => { home = h; if (checkNote.isConnected) draw(); }; // an interview may have started meanwhile
function drawHome() {
  const r = home.rounds.find(x => x.key === set.round), minutes = set.minutes || r.minutes;
  const change = o => { Object.assign(set, o); if (o.language) keep({language: o.language}); if (o.round) { set.problems = []; set.minutes = null; if (many(o.round) && set.how === "generate") set.how = "auto"; } drawHome(); };
  const go = {
    auto: () => begin(),
    generate: () => prepareScreen({kind: "generate", round: set.round, language: set.language, topic: genTopic}),
  };
  const mine = home.library.filter(p => p.round === set.round);
  const left = home.problems.filter(p => p.round === set.round && !p.seen && (noCode(p.round) || p.languages.includes(set.language))).length;
  if (home.agent && checked?.key !== home.agent.key) checkAgent();
  if (!home.agent) checkNote.replaceChildren();
  show(
    top("home"),
    h("main", {class: "start"},
      h("div", {class: "pad"},
        h("h1", {}, "What are you practising today?"),
        checkNote,
        !home.agent && h("p", {class: "warn", style: "margin-top:18px"}, `No AI agent was found on this computer. ${OFFLINE[set.round]}`),
        h("div", {class: "picks", role: "radiogroup", "aria-label": "Round"}, home.rounds.map(x => h("button", {type: "button", class: `pick r-${x.key}`, role: "radio", "aria-checked": String(x.key === set.round), onclick: () => change({round: x.key})}, icon(x.key), h("b", {}, x.name), h("span", {class: "mut"}, `${x.key === set.round ? minutes : x.minutes} min. ${ABOUT[x.key]}`)))),
        h("div", {class: "row"},
          !noCode(set.round) && h("div", {}, h("h3", {}, "Language"), seg("Language", languages(), set.language, v => change({language: v}))),
          !many(set.round) && h("div", {}, h("h3", {}, "Problem"), seg("Problem", [["auto", "Choose for me"], ["generate", "Generate new", !home.agent], ["search", "Search online", !home.agent?.search], ["paste", "Paste my own", !home.agent]], set.how, v => v === "search" ? findScreen() : v === "paste" ? pasteScreen() : change({how: v})))),
        !noCode(set.round) && (!home.java || !home.cpp) && h("p", {class: "mut", style: "margin-top:12px"}, [!home.java && "Java is off because no JDK 17 or newer was found.", !home.cpp && "C++ is off because no C++20 compiler was found.", !home.java && !home.cpp && "New questions, found or pasted, need one of the two as well, because each is tested in two languages."].filter(Boolean).join(" ")),
        set.how === "generate" && h("p", {style: "margin-top:16px;max-width:420px"}, h("label", {}, "Topic (or leave blank)", h("input", {value: genTopic, maxLength: 200, oninput: e => genTopic = e.target.value}))),
        h("p", {class: "mut", style: "margin-top:26px;max-width:70ch"}, set.round === "test" ? "Each run shows which tests pass. Half of them are locked, and you can read those after the test." : set.round === "assist" && !home.agent ? "Without an assistant you change the files yourself. The tasks, the tests and the hints are the same." : set.round === "assist" ? "The assistant sees only the files you share, and you accept or reject each change it proposes. The interviewer watches how you check them." : set.round === "language" ? "You can go through the questions in any order. The interviewer asks about your answers, and hints come only when you ask." : set.round === "talk" ? "You can go through the questions in any order. There is rarely one right answer: say what you would do, why, and what it costs. Nothing needs code." : set.round === "design" ? "The clock pauses while the interviewer replies. Every hint you ask for is recorded." : "You can run your code, but there is no autocomplete. Hints come only when you ask, and each one is recorded."),
        set.how === "auto" && left === 0 && h("p", {class: "mut"}, "You have seen every problem in this round. The one you saw longest ago comes first."),
        h("div", {style: "margin-top:8px"}, btn(set.how === "generate" ? "Write a new problem" : `Start ${minutes}-minute ${set.round === "test" ? "test" : "interview"}`, tryTo(go[set.how]), "go big"))),
      h("div", {class: "pad", style: "padding-inline:28px"},
        home.due.length > 0 && [h("h2", {}, "Work on next"), workOn(r => change({round: r, how: "auto"})), h("div", {style: "height:24px"})],
        mine.length > 0 && [h("h2", {}, "Your questions"), mine.map(p => h("div", {class: "item x"}, h("div", {}, h("b", {}, p.title), h("span", {class: "mut"}, [p.origin[0].toUpperCase() + p.origin.slice(1), p.round !== "design" && p.languages.map(x => NAMES[x]).join(" or "), p.label, p.seen && "Seen"].filter(Boolean).join(". "))), btn("Start", tryTo(() => begin({problems: [p.id]}))))), h("div", {style: "height:24px"})],
        h("h2", {}, "Recent sessions"),
        home.recent.length ? home.recent.map(s => h("div", {class: "item x"}, h("div", {}, h("b", {}, [s.round, NAMES[s.language]].filter(Boolean).join(", ")), h("span", {class: "mut"}, result(s.result), ` ${ago(s.at)}`)), btn(s.result === "Unfinished" ? "Resume" : "Open", tryTo(() => openSession(s.id)), "link"))) : h("p", {class: "mut"}, "Nothing yet. Your first session will appear here."))));
}
const result = s => h("span", {class: /^(Lean )?yes$/i.test(s) ? "res1 ok" : /^(Lean )?no$/i.test(s) ? "res1 bad" : ""}, /^(Lean )?(yes|no)$/i.test(s) ? s : `${s},`);
// One point for each round, the most useful one of the last session. The others wait behind it.
function workOn(practise) {
  const done = m => btn("Done", tryTo(async () => { again(await call("/api/settle", {id: m.id})); }), "link", {"aria-label": `Done: ${m.topic}`});
  const line = (m, first) => h("div", {class: first ? "point" : "point more"}, h(first ? "b" : "span", {}, inline(m.topic)), done(m));
  return [h("p", {class: "mut"}, "From your last reviews. A point goes away when a later session shows you have it, or when you press Done."),
    [...new Set(home.due.map(m => m.round))].map(r => {
      const all = home.due.filter(m => m.round === r), rest = all.slice(1);
      return h("div", {class: "item"}, line(all[0], true), h("div", {class: "point"}, h("span", {class: "mut"}, `${all[0].roundName}, ${ago(all[0].at)}`), btn("Practise this round", () => practise(r), "link", {"aria-label": `Practise ${all[0].roundName}`})),
        rest.length > 0 && h("details", {open: opened.has(r), ontoggle: e => e.target.open ? opened.add(r) : opened.delete(r)}, h("summary", {class: "mut"}, `${rest.length} more from this round`), rest.map(m => line(m))));
    })];
}
const opened = new Set();
let genTopic = "";

// Question bank -----------------------------------------------------------------------------
const bank = {text: "", round: "", topic: "", language: "", done: "", kind: "", by: "title", up: true, picked: null};
const KINDS = {"": "Classic or not", classic: "Classics", own: "Not classics"};
const DONE = {"": "Done or not", no: "Not done yet", yes: "Done before", bad: "Did not go well"};
function drawBank() {
  const all = [...home.problems, ...home.library.filter(p => !p.tested)], roundOf = k => home.rounds.find(r => r.key === k), order = k => home.rounds.findIndex(r => r.key === k);
  if (home.agent && checked?.key !== home.agent.key) checkAgent();
  if (!home.agent) checkNote.replaceChildren();
  const SORT = {title: p => p.title, round: p => order(p.round), topic: p => p.topics[0] || "", time: p => roundOf(p.round).minutes, last: p => !p.last ? 3 : p.last.good === false ? 0 : p.last.good ? 2 : 1};
  const fits = p => (!bank.kind || (bank.kind === "classic") === p.classic) && (!bank.round || p.round === bank.round) && (!bank.topic || p.topics.includes(bank.topic)) && (!bank.language || noCode(p.round) || p.languages.includes(bank.language))
    && (!bank.done || (bank.done === "bad" ? p.last?.good === false : (bank.done === "yes") === p.seen)) && bank.text.toLowerCase().split(/\s+/).every(w => [p.title, p.about, ...p.topics].join(" ").toLowerCase().includes(w));
  const count = h("span", {class: "mut", role: "status"}), body = h("tbody", {}), head = h("tr", {}), panel = h("div", {class: "panel"});
  const narrow = matchMedia("(max-width:1080px)");
  const pick = (p, focus) => {
    bank.picked = p.id;
    for (const row of body.children) { const on = row.dataset.id === p.id; row.className = on ? "on" : ""; const b = row.querySelector("button"); b?.setAttribute("aria-pressed", String(on)); if (on && focus) { b.focus({preventScroll: true}); row.scrollIntoView({block: "nearest"}); } }
    details(p);
  };
  const details = p => {
    const r = roundOf(p.round), start = language => tryTo(async () => { if (!noCode(p.round) && language !== set.language) { set.language = language; keep({language}); } await begin({round: p.round, language, problems: [p.id], minutes: null}); });
    const can = k => p.languages.includes(k) && (k === "python" || home[k]), first = can(set.language) ? set.language : p.languages.find(can), others = {test: "The test adds a second question.", language: "Five other questions about the language come with it.", talk: "Three other questions come with it."}[p.round];
    panel.replaceChildren(...[checkNote, h("h1", {}, p.title), h("p", {}, p.about),
      h("dl", {class: "facts"}, h("dt", {}, "Round"), h("dd", {}, h("span", {class: `tag r-${p.round}`}, r.name)), h("dt", {}, "Time"), h("dd", {}, `${r.minutes} minutes`), h("dt", {}, "Topics"), h("dd", {}, p.topics.join(", ") || "None"), p.classic && [h("dt", {}, "Classic"), h("dd", {}, "A well-known question that many firms ask")], p.label && [h("dt", {}, "Note"), h("dd", {}, p.label)]),
      noCode(p.round) ? h("div", {}, btn("Start", start(set.language), "go"), h("p", {class: "mut", style: "margin:10px 0 0"}, "This round needs no code."))
        : [h("h2", {}, "Start in"), h("div", {class: "starts"}, Object.entries(NAMES).filter(([k]) => p.languages.includes(k)).map(([k, name]) => btn(name, start(k), k === first ? "go" : "", {disabled: !can(k), "aria-label": `Start in ${name}`}))),
          p.languages.some(k => !can(k)) && h("p", {class: "mut"}, `${p.languages.filter(k => !can(k)).map(k => NAMES[k]).join(" and ")} ${p.languages.filter(k => !can(k)).length > 1 ? "are" : "is"} not installed on this computer.`)],
      others && h("p", {class: "mut", style: "margin:10px 0 0"}, others),
      h("h2", {style: "margin-top:26px"}, "Your attempts"),
      !p.tries?.length ? h("p", {class: "mut"}, "None yet.") : p.tries.map(t => h("div", {class: "item x"}, h("div", {}, h("b", {}, NAMES[t.language] || r.name), h("span", {class: "mut"}, ago(t.at))), ended(t), btn(t.result === "Unfinished" ? "Resume" : "Open review", tryTo(() => openSession(t.id))))),
    ].flat(3).filter(Boolean));
  };
  const rows = () => {
    const key = SORT[bank.by], way = bank.up ? 1 : -1, found = all.filter(fits).sort((a, b) => { const x = key(a), y = key(b); return (typeof x === "string" ? x.localeCompare(y) : x - y) * way || a.title.localeCompare(b.title); });
    redraw(head, () => head.replaceChildren(...[["title", "Question"], ["round", "Round"], ["topic", "Topic"], ["time", "Time"], ["last", "Last result"]].map(([k, name]) => h("th", {class: `c-${k}`, "aria-sort": k === bank.by ? bank.up ? "ascending" : "descending" : null}, btn([name, k === bank.by && h("span", {"aria-hidden": "true"}, bank.up ? " ↑" : " ↓")], () => { bank.up = k !== bank.by || !bank.up; bank.by = k; rows(); }, "", {"aria-label": `Sort by ${name.toLowerCase()}`})))));
    body.replaceChildren(...found.map(p => { const e = h("tr", {onclick: () => { pick(p); if (narrow.matches) panel.scrollIntoView({block: "nearest"}); }}, h("td", {class: "c-title"}, btn(p.title, () => {}), p.classic && h("span", {class: "mut"}, " Classic")), h("td", {class: "c-round"}, h("span", {class: `tag r-${p.round}`}, roundOf(p.round).name)), h("td", {class: "c-topic"}, p.topics[0] || ""), h("td", {class: "c-time"}, `${roundOf(p.round).minutes} min`), h("td", {class: "c-last"}, p.last ? ended(p.last) : h("span", {class: "mut"}, p.seen ? "Done before" : "Not done"))); e.dataset.id = p.id; return e; }));
    count.textContent = found.length === all.length ? `${all.length} questions` : `${found.length} of ${all.length} questions`;
    none.hidden = found.length > 0; table.hidden = !found.length;
    const now = found.find(p => p.id === bank.picked) || found[0];
    if (now) pick(now); else panel.replaceChildren(checkNote, h("p", {class: "mut"}, "Choose a question to see it here."));
  };
  const filter = (name, label, options) => h("select", {"aria-label": label, onchange: e => { bank[name] = e.target.value; rows(); }}, options.map(([k, text]) => h("option", {value: k, selected: k === bank[name]}, text)));
  const names = home.topics.filter(t => all.some(p => p.topics.includes(t)));
  const none = h("p", {class: "mut pad", hidden: true}, "No question fits. ", btn("Show all questions", () => { Object.assign(bank, {text: "", round: "", topic: "", language: "", done: "", kind: ""}); drawBank(); }, "link"));
  const table = h("table", {class: "bank", onkeydown: e => {
    const step = {ArrowDown: 1, ArrowUp: -1}[e.key], row = e.target.closest("tbody tr"), next = step === 1 ? row?.nextElementSibling : step && row?.previousElementSibling;
    if (next) { e.preventDefault(); pick(all.find(p => p.id === next.dataset.id), true); }
  }}, h("thead", {}, head), body);
  show(top("bank"), h("main", {class: "find bankpage"}, h("div", {class: "list"}, h("div", {class: "filters"},
    h("input", {type: "search", "aria-label": "Search the questions", placeholder: "Search", value: bank.text, oninput: e => { bank.text = e.target.value.trim(); rows(); }}),
    filter("round", "Round", [["", "All rounds"], ...home.rounds.map(r => [r.key, r.name])]), filter("topic", "Topic", [["", "All topics"], ...names.map(t => [t, t])]),
    filter("language", "Language", [["", "Any language"], ...Object.entries(NAMES)]), filter("kind", "Classic or not", Object.entries(KINDS)), filter("done", "Done or not", Object.entries(DONE)), count), table, none), panel));
  rows();
}
const ended = t => h("span", {class: t.good == null ? "mut" : t.good ? "res1 ok" : "res1 bad"}, t.result);

// Preparing questions -----------------------------------------------------------------------
const STATE = {done: ["ok", "Done"], running: ["", "Running"], failed: ["bad", "Failed"], waiting: ["mut", "Waiting"]};
async function watch(job, draw) {
  const mine = loop = new AbortController();
  draw(job);
  while (job.state === "running" && loop === mine) {
    try { job = await call(`/api/job?id=${job.id}&since=${job.version}`, null, mine.signal); } catch (e) { toast(e); if (e.gone) await new Promise(r => setTimeout(r, 2000)); if (e.name === "AbortError") return; continue; }
    if (loop === mine) draw(job);
  }
}
const back = job => btn("Back", tryTo(async () => {
  if (job?.state === "running") {
    if (!await confirmBox(job.kind === "search" ? "Stop this search?" : "Stop preparing this problem? What is done so far will be lost.", "Stop it")) return;
    await call("/api/job/stop", {id: job.id});
  }
  await goHome();
}));

function prepPanel(job) {
  const r = job.result, ready = job.state === "ready", untested = job.state === "failed" && r.problem;
  const start = tryTo(() => { set.round = r.round; return begin({language: job.language || set.language, problems: [r.problem, ...(second ? [second] : [])]}); });
  let second = "";
  return [
    h("h2", {}, ready ? "Ready" : job.state === "running" ? "Getting it ready" : "This one did not pass"),
    h("div", {"aria-live": "polite"}, job.steps.map(s => h("div", {class: "step"}, h("span", {}, s.name), h("span", {class: STATE[s.state][0]}, STATE[s.state][1])))),
    job.state === "running" && h("p", {class: "mut", style: "margin-top:12px"}, "This usually takes several minutes. Leave this page open."),
    job.reason && h("p", {style: "margin-top:14px"}, job.reason),
    untested && h("p", {}, "You can still practise with it, untested: you get feedback but no verdict, and the model answer is marked unverified."),
    ready && r.label && h("p", {style: "margin-top:14px"}, h("b", {}, `${r.label}. `), "Code cannot confirm that this kind of question is good, so read the debrief with that in mind."),
    r.gaps?.length > 0 && [h("h3", {style: "margin-top:22px"}, r.gaps.length === 1 ? "One gap in the question" : `${r.gaps.length} gaps in the question`), r.gaps.map(g => h("p", {}, `${g.gap} `, h("span", {class: "mut"}, g.choice)))],
    (ready || untested) && r.round === "test" && h("p", {}, h("label", {}, "Second problem ", h("select", {onchange: e => second = e.target.value}, h("option", {value: ""}, "Choose for me"), (home?.library || []).filter(p => p.round === "test" && p.id !== r.problem).map(p => h("option", {value: p.id}, p.title))))),
    (ready || untested) && h("div", {class: "below"}, btn(untested ? "Start untested session" : r.round === "test" ? "Start test" : "Start interview", start, "go")),
  ];
}
const prepareScreen = tryTo(async body => {
  const job = body.id ? body : await call("/api/job", body);
  leave();
  await watch(job, j => show(
    h("header", {}, h("b", {}, "Preparing a problem"), h("div", {class: "r"}, back(j))),
    h("main", {class: "paste"}, h("div", {class: "pad"}, h("h1", {}, j.state === "running" ? "Writing and testing your problem" : j.state === "ready" ? "Your problem is ready" : "This problem did not pass"), h("p", {class: "mut", style: "margin-top:16px;max-width:64ch"}, "You will see its wording when you start. A copy stays in your library on this computer.")), h("div", {class: "pad"}, prepPanel(j)))));
});

let draft = {text: sessionStorage.getItem("swei-pasted") || "", vary: false};
function pasteScreen() {
  leave();
  let job = null;
  const draw = () => {
    const busy = job && job.state !== "failed" && job.state !== "stopped";
    const text = h("textarea", {id: "pasted", style: "height:230px", readOnly: !!busy, oninput: e => draft.text = e.target.value, placeholder: "Paste the question here, with any examples and follow-ups."});
    text.value = draft.text; hold("pasted", text, 20000);
    show(
      h("header", {}, h("b", {}, "Paste my own question"), h("div", {class: "r"}, back(job))),
      h("main", {class: "paste"},
        h("div", {class: "pad"}, h("h2", {}, h("label", {for: "pasted"}, "Your question")), text,
          h("div", {class: "row", style: "margin-top:20px"},
            h("div", {}, h("h3", {}, "Round"), seg("Round", home.rounds.filter(r => !many(r.key)).map(r => [r.key, r.name, busy]), set.round, v => { set.round = v; draw(); })),
            set.round !== "design" && h("div", {}, h("h3", {}, "Language"), seg("Language", languages(busy), set.language, v => { set.language = v; draw(); }))),
          h("h3", {style: "margin-top:22px"}, "Practise it"), seg("Practise it", [[false, "As written", busy], [true, "As a fresh variation", busy]], draft.vary, v => { draft.vary = v; draw(); }),
          h("p", {class: "mut", style: "margin-top:20px;max-width:66ch"}, "Your agent's provider receives this question. The saved copy stays on this computer. Do not paste anything you agreed to keep confidential."),
          !busy && h("div", {}, btn("Check this question", tryTo(async () => { const j = await call("/api/job", {kind: "paste", round: set.round, language: set.language, text: draft.text, vary: draft.vary}); await watch(j, x => { job = x; draw(); }); }), "go"))),
        h("div", {class: "pad"}, job ? prepPanel(job) : [h("h2", {}, "What happens next"), h("p", {class: "mut"}, "Your agent turns it into a full problem and settles any gaps. Then it is tested the same way as the built-in ones: solutions in two languages must agree, wrong and slow answers must fail, and a separate attempt must solve it from the wording alone.")])));
  };
  draw();
}

let query = {company: "", topic: ""}, found = null;
function findScreen(running) {
  leave();
  let job = running || found;
  const field = (id, label) => { const i = h("input", {id, maxLength: 200, oninput: e => query[id] = e.target.value}); i.value = query[id]; return h("div", {style: "flex:1"}, h("h3", {style: "margin-top:0"}, h("label", {for: id}, label)), i); };
  const links = s => s.map((x, i) => [i ? "; " : "", h("a", {href: x.url, target: "_blank", rel: "noopener noreferrer"}, `${x.type}, ${x.date}`)]);
  const use = (i, vary) => prepareScreen({kind: "found", search: job.id, index: i, vary, language: set.language});
  const draw = () => {
    const r = job?.state === "ready" ? job.result : null, m = r?.match || {}, any = m.round || m.language || m.minutes;
    show(
      h("header", {}, h("b", {}, "Find questions online"), h("span", {class: "mut"}, `Searches public pages with ${home.agent.label}`), h("div", {class: "r"}, back(job))),
      h("main", {class: "find"},
        h("div", {class: "pad"},
          h("form", {style: "display:flex;gap:12px;align-items:end;flex-wrap:wrap", onsubmit: tryTo(async e => { e.preventDefault(); const j = await call("/api/job", {kind: "search", ...query}); await watch(j, x => { job = x; if (x.state === "ready") found = x; draw(); }); })},
            field("company", "Company (or leave blank)"), field("topic", "Topic (or leave blank)"), h("button", {class: "go", disabled: job?.state === "running", style: "height:45px"}, "Search")),
          h("p", {class: "mut", style: "margin:18px 0 6px", "aria-live": "polite"}, !job ? "Only public pages are searched. The wording stays hidden until you start, so you meet it fresh." : job.state === "running" ? "Searching. This can take a few minutes." : r ? `${r.questions.length} question${r.questions.length === 1 ? "" : "s"} found. The wording stays hidden until you start, so you meet it fresh.` : job.reason || "The search was stopped."),
          r?.questions.map((q, i) => h("div", {class: "item x"}, h("div", {}, h("b", {}, q.title), h("span", {class: "mut"}, `${home.rounds.find(x => x.key === q.round).name}. `, links([q.source]))), btn("Use as found", () => use(i, false)), btn("Fresh variation", () => use(i, true)))),
          r?.questions.length > 0 && h("p", {class: "mut", style: "margin-top:16px"}, `You will answer in ${NAMES[set.language]}. We cannot confirm that a company really asked a question.`)),
        h("div", {class: "pad", style: "padding-inline:28px"},
          r?.company ? [h("h2", {}, `What people report about ${r.company}`),
            r.brief.map(b => h("div", {class: "item"}, h("b", {}, b.label), h("span", {}, `${b.text} `), h("span", {class: "mut"}, links(b.sources)))),
            r.notFound && h("div", {class: "item"}, h("b", {}, "Not found"), h("span", {class: "mut"}, r.notFound)),
            any ? [h("div", {class: "below"}, btn("Match my session to this", tryTo(async () => { Object.assign(set, {how: "auto", problems: []}, m.round && {round: m.round}, m.language && {language: m.language}, {minutes: m.minutes}); await goHome(); toast("Your session is set to match. Change anything you like, then start."); }))),
              h("p", {class: "mut", style: "margin-top:12px"}, `Will set: ${[m.round && home.rounds.find(x => x.key === m.round).name.toLowerCase(), m.language && NAMES[m.language], m.minutes && `${m.minutes} minutes`].filter(Boolean).join(", ")}. ${m.minutes ? "" : "Length stays at our default because none was found. "}Scoring does not change.`)] : r.brief.length === 0 && h("p", {class: "mut"}, "No sourced reports were found, so there is nothing to match.")]
            : h("p", {class: "mut"}, "Add a company to also see what people report about its interviews."))));
  };
  if (running) watch(running, x => { job = x; if (x.state === "ready") found = x; draw(); });
  else draw();
}

// The interview -----------------------------------------------------------------------------
let v, ui, editor, clockTimer, saving = {}, typedAt = 0;
// In the order they were made: a review must not overtake the comment added just before it.
let queue = Promise.resolve();
const act = (type, more) => { const body = {type, session: v.id, tab: TAB, ...more}; return queue = queue.catch(() => {}).then(() => call("/api/act", body)); };
const send = tryTo(act);

function typing() { if (Date.now() - typedAt > 1500) { typedAt = Date.now(); act("typing").catch(() => {}); } }
// One save at a time for each file, and nothing that depends on a save starts before it has arrived.
function later(name, text, fn) { const s = saving[name] ??= {name}; clearTimeout(s.t); unsaved(d => d[name] = text); s.fn = fn; s.n = (s.n || 0) + 1; s.t = setTimeout(() => store(s).catch(e => { if (!v.over) toast(e); }), 500); }
// What has not reached the server yet, for a reload that comes first.
function unsaved(change) {
  const id = `swei-unsaved-${v.id}`;
  try { const d = JSON.parse(sessionStorage.getItem(id) || "{}"); change?.(d); Object.keys(d).length ? sessionStorage.setItem(id, JSON.stringify(d)) : sessionStorage.removeItem(id); return d; } catch { return {}; }
}
function recover() {
  for (const [name, text] of v.over ? [] : Object.entries(unsaved())) {
    const [kind, id] = [name.slice(0, 4) === "code" ? "code" : "notes", name.slice(name.indexOf(":") + 1)];
    if (kind === "notes" && id in v.notes) { v.notes[id] = text; later(name, text, () => act("notes", {section: id, text})); }
    else if (kind === "code" && v.part === 1) { for (const p of v.problems) { if (p.files && id in p.files) p.files[id] = text; else if (p.id === id) p.code = p.answer = text; } later(name, text, () => act("code", {problem: id, text})); }
  }
}
function store(s) {
  clearTimeout(s.t);
  const fn = s.fn, n = s.n; s.fn = null;
  if (fn) s.p = (s.p || Promise.resolve()).catch(() => {}).then(fn).then(() => { if (s.n === n) unsaved(d => delete d[s.name]); }).catch(e => { if (s.n === n) s.fn = fn; throw e; });
  return s.p || Promise.resolve();
}
const flush = () => Promise.all(Object.values(saving).map(store));
globalThis.saveAll = async () => { await queue.catch(() => {}); await flush(); return true; };
globalThis.closeAll = async () => { await saveAll(); await call("/api/quit", {idle: true}).catch(() => {}); return true; }; // the Mac app calls this before it closes
addEventListener("hashchange", () => location.reload()); // a new address was opened in this tab
addEventListener("pageshow", () => { leaving = false; });
addEventListener("pagehide", () => { leaving = true; sessionStorage.setItem("swei-tab", TAB); flush().catch(() => {}); });

function enter(view) {
  leave(); v = view; saving = {};
  v.state === "live" ? sessionStorage.setItem("swei-live", v.id) : sessionStorage.removeItem("swei-live");
  if (v.state === "done") return debrief();
  ui = {editorFor: null, chatSeen: 0, notes: null};
  ui.clock = h("span", {class: "clock", role: "timer", "aria-label": "Time left"});
  recover();
  layout(); update();
  clockTimer = setInterval(tickClock, 250);
  poll();
}
async function poll() {
  const mine = loop = new AbortController();
  while (loop === mine) {
    try {
      const next = await call(`/api/session?since=${v.version}`, null, mine.signal);
      if (loop !== mine) return;
      if (!next || next.id !== v.id) return goHome();
      const was = v; v = next; v.got = performance.now(); keepStale();
      if (was.tab === TAB && v.tab && v.tab !== TAB && v.state === "live") {
        for (const s of Object.values(saving)) clearTimeout(s.t);
        const id = `swei-unsaved-${v.id}`, last = sessionStorage.getItem(id);
        saving = {}; sessionStorage.removeItem(id); leave(); // the other tab may have newer text, so ours needs a decision
        const back = mine => tryTo(async () => { if (mine) sessionStorage.setItem(id, last); await goHome(); });
        return show(h("header", {}, h("b", {}, "Mock interview")), h("div", {class: "wait", role: "status"}, h("p", {}, "This interview is now open in another tab."),
          last && h("p", {}, "The last thing you typed here had not been saved yet."),
          h("div", {class: "below"}, btn("Continue here instead", back(false), "go"), last && btn("Continue here with what I typed last", back(true)))));
      }
      if (v.state === "done" && (was.state !== "done" || !was.report?.judged && v.report?.judged)) return enter(v); // a quick review can end between two answers
      if (was.state === "done") debrief(); else { if (was.part !== v.part || was.stage !== v.stage || was.current !== v.current || was.state !== v.state) layout(); update(); }
    } catch (e) { if (e.name === "AbortError") return; toast(e); await new Promise(r => setTimeout(r, 1500)); }
  }
}
function tickClock() {
  v.got ??= performance.now();
  const left = Math.max(0, v.left - (v.ticking ? (performance.now() - v.got) / 1000 : 0));
  ui.clock.textContent = mmss(left);
  if (left <= 0 && !ui.last) { ui.last = true; flush().catch(() => {}); } // the last keystrokes still count
  ui.clock.className = "clock" + (!v.ticking ? " off" : left < 300 ? " low" : "");
  if (ui.paused) ui.paused.textContent = !v.ticking && !v.over && v.state === "live" ? "Paused" : "";
}
const unsent = () => { const n = v.part === 2 && Object.keys(ui.drafts || {}).find(k => ui.drafts[k].trim()); return n ? `Your comment on line ${n} has not been added yet. ` : ""; };
const unopened = () => { const n = many(v.round) ? v.problems.length - v.opened.length : 0; return n ? `You have not opened ${n} of the questions. ` : ""; };
const keepDrafts = () => sessionStorage.setItem(`swei-comment-${v.id}`, JSON.stringify([ui.open, ui.drafts]));
const end = tryTo(async () => {
  await ui.adding;
  if (!v.over && !await confirmBox(`${unsent()}${unopened()}${v.round === "test" ? "Finish the test now? You cannot come back to it." : "End the interview now? Your debrief comes next."}`, v.round === "test" ? "Finish test" : "End interview")) return;
  await flush().catch(e => { if (!v.over) throw e; }); await act("end");
});

function talkPanel(tutor) {
  ui.chat = h("div", {class: "chat", role: "log", "aria-label": tutor ? "Tutoring" : "Conversation", tabIndex: 0});
  ui.box = h("textarea", {placeholder: tutor ? 'Answer, or type "just tell me". Enter sends it.' : "Explain your thinking. Enter sends it.", "aria-label": tutor ? "Your answer" : "Message to the interviewer",
    oninput: tutor ? null : typing,
    onkeydown: e => { if (e.key === "Enter" && !e.shiftKey && !e.isComposing) { e.preventDefault(); say(tutor); } }});
  hold(`${tutor ? "tutor" : "say"}-${v.id}`, ui.box, 8000);
  return [ui.warn = h("div", {}), ui.chat, h("div", {class: "say"}, ui.box)];
}
const say = tryTo(async tutor => {
  const text = ui.box.value.trim(); if (!text) return;
  if (!tutor) await flush();
  ui.box.value = ""; forget(`${tutor ? "tutor" : "say"}-${v.id}`);
  try { await act(tutor ? "tutor" : "message", {text}); } catch (e) { ui.box.value = text; throw e; }
});
function drawChat(items, replying, name) {
  const c = ui.chat, atEnd = c.scrollHeight - c.scrollTop - c.clientHeight < 60 || !ui.chatSeen;
  const role = {interviewer: "i", you: "y"};
  c.replaceChildren(...items.map(m => m.who === "system" ? h("div", {class: "sys"}, m.text) : h("div", {class: `m ${role[m.who]}${m.kind === "hint" ? " hint" : ""}`}, m.who === "you" ? m.text : rich(m.text))), replying ? h("div", {class: "sys"}, name) : "");
  ui.chatSeen = items.length;
  if (atEnd) c.scrollTop = c.scrollHeight;
}
function stageText(s, i, many) {
  return [h("h3", {class: "mut", style: i ? "" : "margin-top:0"}, many ? `Stage ${i + 1}: ${s.title}` : s.title), rich(s.prompt), s.signature && s.signature !== "unchanged" && [h("h3", {}, "Signature"), h("pre", {class: "ex"}, s.signature)], h("h3", {}, s.examples.length > 1 ? "Examples" : "Example"), s.examples.map(x => h("pre", {class: "ex"}, x))];
}
function edit(parent, id, doc, file) {
  return create(parent, {doc, lang: v.language, label: file, onChange: text => { for (const r of [v.problems[v.current].run, v.problems[v.current].own]) if (r) r.stale = true; drawStale(); ui.saved.textContent = "Saving"; typing(); const saved = ui.saved; later("code:" + id, text, async () => { try { await act("code", {problem: id, text}); saved.textContent = "Saved"; } catch (e) { saved.textContent = "Not saved"; throw e; } }); }});
}
const owns = {}; // what is typed in "Try your own input", for each problem
const OLD = "This is from before your last change. Run it again.";
/** What is typed but not saved yet is unknown to the server, so its view would call an old result current. */
function keepStale() {
  const typed = Object.keys(unsaved()).filter(k => k.startsWith("code:")).map(k => k.slice(5));
  for (const p of v.problems) if (typed.some(k => k === p.id || p.files && k in p.files)) for (const r of [p.run, p.own]) if (r) r.stale = true;
}
function drawStale() { const p = v.problems[v.current]; if (ui.oldRun) { const old = !!p.run?.stale; ui.out.classList.toggle("stale", old); ui.score.classList.toggle("old", old); ui.scoreOld.textContent = old ? " before your last change" : ""; ui.oldRun.hidden = !p.run?.stale; ui.oldOwn.hidden = !p.own?.stale; } }
function runParts(p) {
  ui.out = h("div", {class: "runs"}); ui.saved = h("span", {class: "mut"}, "Saved");
  const run = tryTo(async () => { ui.pane(0); await flush(); await act("run"); });
  const submit = tryTo(async () => { ui.pane(0); await flush(); await act("submit"); });
  ui.run = btn("Run tests", run); ui.submit = btn({live: "Submit stage", review: "Submit fix"}[v.round] || "Submit", submit, "go"); ui.tip = h("span", {class: "mut"});
  ui.own = h("textarea", {class: "code", "aria-label": "Your own input, one call per line", oninput: e => { owns[v.id + p.id] = e.target.value; typing(); }}); ui.own.value = owns[v.id + p.id] ?? sessionStorage.getItem(`swei-own-${v.id}-${p.id}`) ?? p.own?.text ?? p.stages[0].examples[0].replace(/ {2}→.*/gm, "");
  hold(`own-${v.id}-${p.id}`, ui.own, 4000);
  ui.tryRun = btn("Run it", tryTo(async () => { await flush(); await act("try", {text: ui.own.value}); }));
  ui.ownOut = h("div", {"aria-live": "polite"});
  ui.ownBox = h("div", {class: "own"}, h("p", {class: "mut"}, "Edit the calls below. You decide whether the answer is right."), ui.own, h("div", {class: "below"}, ui.tryRun), ui.oldOwn = h("p", {class: "mut", role: "status", hidden: true}, OLD), ui.ownOut);
  const cases = h("div", {class: "runs"}, ui.oldRun = h("p", {class: "mut", role: "status", hidden: true}, OLD), ui.out);
  ui.score = h("span", {class: "score", role: "status"}, ui.scoreText = h("span", {}), ui.scoreOld = h("span", {})); ui.ran = null;
  const panes = {Tests: cases, "Try your own input": ui.ownBox}, names = h("div", {class: "files", role: "tablist", "aria-label": "Results"});
  ui.pane = i => { Object.values(panes).forEach((e, k) => e.hidden = k !== i); redraw(names, () => names.replaceChildren(...Object.keys(panes).map((n, k) => btn(n, () => ui.pane(k), "file", {role: "tab", "aria-selected": String(k === i)})))); };
  ui.pane(0);
  return [ui.results = h("div", {class: "out"}, h("div", {class: "outhead"}, names, ui.score), h("div", {class: "outbody"}, cases, ui.ownBox)), h("div", {class: "act"}, ui.run, ui.submit, ui.tip)];
}
// Tests: a list on the left, the one that was picked on the right ---
const ENDED = {passed: ["ok", "✓", "Passed"], failed: ["bad", "✕", "Failed"], crashed: ["bad", "✕", "Crashed"], slow: ["bad", "✕", "Too slow"], "not run": ["mut", "–", "Not run"]};
const lock = () => { const e = h("span", {class: "lock"}); e.innerHTML = '<svg viewBox="0 0 16 16" width="13" height="13" aria-hidden="true"><path d="M4.5 7V5a3.5 3.5 0 0 1 7 0v2" fill="none" stroke="currentColor" stroke-width="1.6"/><rect x="3" y="7" width="10" height="7" rx="1.5" fill="currentColor"/></svg>'; return e; };
/** items: {name, state, locked, detail()}. Returns the element; `first` is the one to open. */
function testList(items, first) {
  const names = h("div", {class: "tnames", role: "tablist", "aria-label": "Tests", "aria-orientation": "vertical"}), detail = h("div", {class: "tdetail", tabIndex: 0, role: "tabpanel"});
  const pick = i => {
    redraw(names, () => names.replaceChildren(...items.map((x, k) => { const [cls, mark, word] = ENDED[x.state]; return btn([h("span", {class: cls, "aria-hidden": "true"}, mark), h("span", {}, x.name), x.locked && lock()], () => pick(k), "tname", {role: "tab", "aria-selected": String(k === i), "aria-label": `${x.name}${x.locked ? ", locked" : ""}, ${word.toLowerCase()}`}); })));
    const x = items[i], [cls, , word] = ENDED[x.state];
    detail.setAttribute("aria-label", x.name); detail.scrollTop = 0;
    detail.replaceChildren(h("div", {class: "thead"}, h("b", {}, x.name), h("span", {class: cls}, word)), ...[x.detail()].flat(9).filter(Boolean));
  };
  pick(first);
  return h("div", {class: "tp"}, names, detail);
}
/** One case: {text, call, expected, got, error, stdout}, with values as text. The first wrong call is marked. */
function caseDetail(c) {
  const lines = c.text.split("\n"), at = Number(c.call?.match(/^call (\d+), /)?.[1] || 0), fact = (name, value, cls) => [h("dt", {}, name), h("dd", {class: cls || ""}, value)];
  const [input, want] = lines.length > 1 ? [null, null] : c.text.split(/ {2}→ {2}/);
  return [input == null ? h("pre", {class: "ex calls"}, lines.map((x, i) => h("div", {class: i === at && at ? "wrong" : ""}, x))) : null,
    h("dl", {}, input != null && fact("Input", input), at > 0 && fact("Wrong at", c.call.replace(/^call \d+, /, "")), (c.expected ?? want) != null && fact("Expected", c.expected ?? want), c.error ? fact("Error", c.error, "bad") : c.got != null && fact("Got", c.got, c.state === "passed" ? "" : "bad"), c.stdout && fact("Printed", c.stdout))];
}
const firstBad = items => Math.max(0, items.findIndex(x => !["passed", "not run"].includes(x.state)));
function drawRun(p) {
  const r = p.run, key = JSON.stringify([p.id, v.stage, r && [r.at, r.rows, r.locked, r.fatal]]);
  if (ui.ran === key) return; // the test they picked stays open
  ui.ran = key;
  const when = v.round === "test" ? "It runs every time you run the tests." : "It runs when you submit.";
  const open = p.tests.map((t, i) => {
    const x = r?.rows[i];
    return {name: t.name, state: !x ? "not run" : x.ok ? "passed" : !x.error ? "failed" : x.error.startsWith("Ran out of time") ? "slow" : "crashed",
      detail: () => [r && !r.fatal && !x && h("p", {class: "mut"}, "Your program stopped before this test."), caseDetail({text: t.text, ...(x && !x.ok ? {call: x.call, error: x.error, expected: lit(x.expected), got: lit(x.got)} : {}), stdout: x?.stdout})]};
  });
  const ran = r?.locked?.length > 0;
  const locked = (ran ? r.locked : p.locked.map(name => ({name, state: "not run"}))).map(x => ({...x, locked: true, detail: () => h("p", {class: "mut"}, `This test is locked. It stands for a group of hidden cases. ${when} You can read it after the interview.`)}));
  const items = [...open, ...locked], counted = ran ? items : open, good = counted.filter(x => x.state === "passed").length;
  ui.score.className = `score ${!r ? "" : !r.fatal && good === counted.length ? "ok" : "bad"}`;
  ui.scoreText.textContent = !r ? "" : r.fatal ? "Your code did not run" : `${good} of ${counted.length} ${ran ? "" : "open tests "}passed`;
  ui.out.replaceChildren(...[r?.fatal && h("pre", {class: "fatal"}, r.fatal), testList(items, firstBad(items))].filter(Boolean));
}
function editorPanel(p) {
  if (editor && ui.editorFor === p.id) return ui.panel; // a new stage keeps the text, the cursor and undo
  ui.editorFor = p.id;
  const parts = runParts(p);
  ui.cm = h("div", {class: "cm"});
  editor?.destroy();
  editor = edit(ui.cm, p.id, p.code, p.file);
  return ui.panel = h("div", {class: "ed"}, h("div", {class: "tab"}, h("span", {}, p.file), ui.saved), ui.cm, parts);
}

// Language questions: some have a program to read in place of an editor ---
function readPanel(p) {
  const kept = !p.kind || p.kind === "code";
  ui.reader?.destroy(); ui.reader = null; ui.predict = null;
  if (kept) return editorPanel(p);
  editor?.destroy(); editor = null; ui.editorFor = null;
  if (!p.shown) return null;
  const cm = h("div", {class: "cm"}), name = p.kind === "predict" ? "The program" : "The code";
  ui.reader = create(cm, {doc: p.shown, lang: v.language, label: name, onChange() {}});
  ui.reader.lock(true);
  if (p.kind === "predict") {
    ui.saved = h("span", {class: "mut"});
    ui.predict = h("textarea", {class: "code", id: "predict", spellcheck: "false", oninput: e => { typing(); const text = p.answer = e.target.value, saved = ui.saved; saved.textContent = "Saving"; later("code:" + p.id, text, async () => { try { await act("code", {problem: p.id, text}); saved.textContent = "Saved"; } catch (x) { saved.textContent = "Not saved"; throw x; } }); }});
    ui.predict.value = p.answer; cap(ui.predict, 20000);
  }
  return h("div", {class: "ed"}, h("div", {class: "tab"}, name), cm, ui.predict && h("div", {class: "predict"}, h("div", {class: "tab"}, h("label", {for: "predict"}, "What does it print?"), ui.saved), ui.predict));
}

// The AI-assisted round: files in the middle, the interviewer and the assistant on the right ---
function filesPanel(p) {
  const parts = runParts(p);
  Object.assign(ui, {editors: {}, hosts: {}, states: Object.fromEntries(Object.values(v.changes).map(c => [c.id, c.state])), viewing: null, unread: 0});
  ui.names = h("div", {class: "files", role: "tablist", "aria-label": "Files"});
  ui.cm = h("div", {class: "slot"});
  ui.change = h("div", {class: "slot", hidden: true});
  const last = v.asks.findLast(m => m.who === "you");
  ui.shared = new Set(last?.shared || []);
  const panel = h("div", {class: "ed"}, h("div", {class: "tab"}, ui.names, ui.saved), ui.cm, ui.change, parts);
  openFile(p.file);
  return panel;
}
function openFile(name) {
  const files = v.problems[0].files;
  if (!ui.editors[name]) ui.editors[name] = edit(ui.hosts[name] = ui.cm.appendChild(h("div", {class: "cm"})), name, files[name], name);
  for (const [n, e] of Object.entries(ui.hosts)) e.hidden = n !== name;
  editor = ui.editors[name]; ui.file = name; ui.viewing = null;
  ui.cm.hidden = ui.results.hidden = false; ui.change.hidden = true;
  drawNames();
}
function drawNames() {
  redraw(ui.names, () => ui.names.replaceChildren(...Object.keys(v.problems[0].files).map(n => btn(n, () => openFile(n), "file", {role: "tab", "aria-selected": String(n === ui.file && !ui.viewing)}))));
}
function viewChange(id) {
  const c = v.changes[id];
  ui.viewing = id; ui.cm.hidden = ui.results.hidden = true; ui.change.hidden = false;
  const decide = accept => tryTo(async () => { await flush(); await act("decide", {id, accept}); });
  ui.change.replaceChildren(
    h("div", {class: "act top"}, h("b", {}, `${c.isNew ? "New file" : "Proposed change to"} ${c.file}`), h("span", {class: "mut"}, count(c))),
    h("div", {class: "diff", tabIndex: 0, role: "region", "aria-label": `Proposed change to ${c.file}`}, diffLines(c.diff)),
    h("div", {class: "act"}, c.state === "open" ? [btn("Accept", decide(true), "go", {disabled: v.over}), btn("Reject", decide(false), "", {disabled: v.over})] : h("span", {}, c.state === "accepted" ? "You accepted this." : "You rejected this."), btn("Back to the code", () => openFile(ui.file), "link")));
  drawNames();
}
const count = c => { const n = m => c.diff.filter(x => x[0] === m).length; return `${n("+")} added, ${n("-")} removed`; };
const diffLines = diff => diff.map(([m, text]) => m === "@" ? h("div", {class: "dl code gap"}, h("span", {}, "⋯")) : h("div", {class: `dl code ${{"+": "add", "-": "del"}[m] || ""}`}, h("span", {}, `${m} ${text}`)));
function sidePanel(hint) {
  const inter = h("div", {class: "side"}, talkPanel(), ui.acts = h("div", {class: "below"}, hint));
  ui.asks = h("div", {class: "chat", role: "log", "aria-label": "Assistant", tabIndex: 0});
  ui.askBox = h("textarea", {"aria-label": "Message to the assistant", placeholder: "Tell the assistant what to do", oninput: typing, onkeydown: e => { if (e.key === "Enter" && !e.shiftKey && !e.isComposing) { e.preventDefault(); ask(); } }});
  hold(`ask-${v.id}`, ui.askBox, 8000);
  ui.chips = h("div", {class: "chips", role: "group", "aria-label": "Files to share with the assistant"});
  ui.stop = btn("Stop", () => send("stop_assistant"));
  const helper = h("div", {class: "side"}, ui.asks, h("div", {class: "say"}, h("div", {class: "mut", style: "font-size:13px"}, "Share with the assistant. It sees only this and what you write here, not the tasks, the test results or the interviewer."), ui.chips, ui.askBox), h("div", {class: "below"}, ui.stop));
  const tabs = {interviewer: inter, assistant: helper};
  ui.pick = k => {
    ui.side = k; if (k === "interviewer") ui.unread = 0;
    for (const [n, e] of Object.entries(tabs)) e.hidden = n !== k;
    ui.sides.replaceChildren(...Object.keys(tabs).map(n => btn(n === "assistant" ? "Assistant" : ui.unread ? `Interviewer, ${ui.unread} new` : "Interviewer", () => { ui.pick(n); (n === "assistant" ? ui.askBox : ui.box).focus(); }, n !== k && n === "interviewer" && ui.unread ? "new" : "", {role: "tab", "aria-selected": String(n === k)})));
  };
  ui.sides = h("div", {class: "seg", role: "tablist", "aria-label": "Who you are talking to", style: "margin-bottom:14px"});
  ui.pick("interviewer");
  if (v.alone && !v.asks.length) ui.sides.hidden = true;
  return h("div", {class: "talk"}, ui.sides, inter, helper);
}
const ask = tryTo(async () => {
  const text = ui.askBox.value.trim(); if (!text) return;
  await flush();
  ui.askBox.value = ""; forget(`ask-${v.id}`);
  try { await act("ask", {text, shared: [...ui.shared]}); } catch (e) { ui.askBox.value = text; throw e; }
});
function drawAssist() {
  const files = v.problems[0].files;
  for (const c of Object.values(v.changes)) {
    if (c.state === "accepted" && ui.states[c.id] === "open") { ui.editors[c.file]?.set(files[c.file]); if (ui.viewing === c.id) { openFile(c.file); editor.focus(); } }
    else if (c.state !== "open" && ui.viewing === c.id && ui.states[c.id] === "open") { openFile(ui.file); editor.focus(); }
    ui.states[c.id] = c.state;
  }
  drawNames();
  redraw(ui.chips, () => ui.chips.replaceChildren(...["README.md", ...Object.keys(files)].map(n => btn(n, () => { ui.shared.has(n) ? ui.shared.delete(n) : ui.shared.add(n); drawAssist(); }, "chip", {"aria-pressed": String(ui.shared.has(n)), disabled: v.over}))));
  const seen = v.chat.filter(m => m.who === "interviewer").length;
  if (ui.side === "assistant" && ui.heard != null && seen > ui.heard) ui.unread += seen - ui.heard;
  if (seen !== ui.heard) { ui.heard = seen; ui.pick(ui.side); }
  const key = JSON.stringify([v.asks.length, v.helping, Object.values(v.changes).map(c => c.state)]);
  if (key !== ui.asksKey) {
    ui.asksKey = key;
    ui.asks.replaceChildren(...v.asks.flatMap(m => m.who === "you" ? [h("div", {class: "m y"}, m.text), h("div", {class: "sys", style: "align-self:flex-end"}, m.shared.length ? `Shared ${m.shared.join(", ")}` : "Shared no files")]
      : [m.text && h("div", {class: "m i"}, rich(m.text)), ...m.changes.map(id => { const c = v.changes[id]; return h("div", {class: "card"}, h("div", {}, h("b", {}, c.file), h("span", {class: "mut"}, count(c))), h("span", {class: c.state === "accepted" ? "ok" : "mut"}, {open: "", accepted: "Accepted", rejected: "Rejected"}[c.state]), btn(c.state === "open" ? "Review" : "View", () => viewChange(id))); })].filter(Boolean)),
      v.helping ? h("div", {class: "sys"}, "Assistant is working.") : v.asks.length ? "" : h("div", {class: "sys"}, "It has not seen any of your files yet. Choose what to share, then ask."));
    ui.asks.scrollTop = ui.asks.scrollHeight;
  }
  ui.stop.hidden = !v.helping; ui.askBox.disabled = v.over;
}
function layout() {
  const p = v.problems[v.current], keep = ui.box?.value || "", hadFocus = document.activeElement === ui.box, inEditor = ui.cm?.contains(document.activeElement);
  if (v.state === "reviewing") {
    show(h("header", {class: `r-${v.round}`}, h("b", {}, "Debrief"), h("span", {class: "mut"}, v.roundName)), h("p", {class: "wait", role: "status"}, noCode(v.round) ? "Writing your review. This can take a minute or two." : "Running the hidden tests and writing your review. This can take a minute or two."));
    clearInterval(clockTimer); dropEditors(); ui.reviewing = true; return;
  }
  const steps = n => h("div", {class: "steps", "aria-hidden": "true"}, Array.from({length: n}, (_, i) => h("i", {class: i < now || done && i === now ? "d" : i === now ? "n" : ""})));
  const now = v.round === "review" ? v.part - 1 : v.stage, done = v.round === "review" ? v.reviewSent : v.finished;
  ui.hints = h("span", {class: "mut"});
  const label = v.round === "live" ? [steps(v.stages), h("span", {class: "mut"}, `Stage ${v.stage + 1} of ${v.stages}`)] : v.round === "review" ? [steps(2), h("span", {class: "mut"}, `Part ${v.part} of 2: ${v.part === 1 ? "fix the bug" : "review the change"}`)] : v.round === "assist" ? ui.steps = h("span", {class: "mut"}) : many(v.round) ? h("span", {class: "mut"}, `Question ${v.current + 1} of ${v.problems.length}`) : null;
  ui.paused = v.round === "design" ? h("span", {class: "mut"}) : null;
  const head = h("header", {class: `r-${v.round}`}, h("b", {}, v.roundName), !noCode(v.round) && h("span", {class: "mut"}, NAMES[v.language]), label,
    h("div", {class: "r"}, v.round === "test" ? h("span", {class: "mut"}, "No interviewer in this round") : ui.hints, ui.paused, ui.clock, btn(v.round === "test" ? "Finish test" : "End interview", end)));
  const hint = () => btn("Ask for a hint", () => send("hint"));
  const skip = tryTo(async () => { if (await confirmBox("Move on without solving this? It counts against you, and you cannot come back.", "Move on")) { await flush(); await act("skip"); } });
  const tag = p.label && h("p", {class: "mut"}, `${p.label}.`);
  let body;
  if (v.round === "test") {
    body = h("main", {class: "test"}, h("div", {}, h("div", {class: "seg", role: "tablist", style: "margin-bottom:20px"}, v.problems.map((q, i) => h("button", {type: "button", role: "tab", "aria-selected": String(i === v.current), onclick: tryTo(async () => { await flush(); await act("problem", {index: i}); })}, `Problem ${i + 1}${q.submitted ? ", submitted" : ""}`))), h("h2", {}, p.title), tag, stageText(p.stages[0], 0, false).slice(1)), editorPanel(p));
  } else if (many(v.round)) {
    const go = i => tryTo(async () => { await flush(); await act("problem", {index: i}); }), read = readPanel(p);
    const next = v.problems.findIndex((_, i) => i > v.current && !v.opened.includes(i)), rest = v.problems.findIndex((_, i) => !v.opened.includes(i)), to = next < 0 ? rest : next;
    ui.tabs = h("div", {class: "seg", role: "tablist", "aria-label": "Questions", style: "margin-bottom:20px"}, v.problems.map((_, i) => h("button", {type: "button", role: "tab", "aria-selected": String(i === v.current), "aria-label": `Question ${i + 1}${v.opened.includes(i) ? "" : ", not opened yet"}`, onclick: go(i)}, String(i + 1))));
    body = h("main", {class: read ? "live" : "test"}, h("div", {}, ui.tabs, h("h2", {}, p.title), tag, p.stages ? stageText(p.stages[0], 0, false).slice(1) : rich(p.prompt), p.kind === "explain" && h("p", {class: "mut"}, "Answer in the conversation, as you would out loud.")), read,
      h("div", {class: "talk"}, h("h2", {}, "Interviewer"), talkPanel(), ui.acts = h("div", {class: "below"}, hint(), to >= 0 && btn("Next question", go(to)))));
  } else if (v.round === "design") {
    ui.notes = {};
    body = h("main", {class: "design"}, h("div", {}, h("h2", {}, p.title), tag, rich(p.prompt), p.facts && h("details", {style: "margin-bottom:16px"}, h("summary", {}, h("b", {}, "Answers to your questions")), h("p", {class: "mut", style: "margin-top:8px"}, "No AI is here to answer, so write down what you would ask first. Then open the questions you had."), p.facts.map(f => h("details", {class: "fact"}, h("summary", {}, f.ask), h("p", {}, inline(f.answer))))), h("div", {class: "notes"}, Object.entries(v.notes).map(([k, text]) => {
      const t = ui.notes[k] = h("textarea", {oninput: e => { typing(); const value = e.target.value; later("notes:" + k, value, () => act("notes", {section: k, text: value})); }}); t.value = text; cap(t, 20000);
      return h("label", {}, k, t);
    }))), h("div", {class: "talk"}, h("h2", {}, "Interviewer"), talkPanel(), ui.acts = h("div", {class: "below"}, hint())));
  } else if (v.round === "assist") {
    const tasks = h("div", {}, p.stages.map((s, i) => h("details", {open: i === 0, class: "task"}, h("summary", {}, h("b", {}, `Task ${i + 1}: ${s.title}`)), stageText(s, 0, false).slice(1))));
    const readme = h("div", {hidden: true}, rich(p.readme));
    const tabs = h("div", {class: "seg", role: "tablist", "aria-label": "Tasks or README", style: "margin-bottom:16px"});
    const pick = k => { tasks.hidden = k !== "Tasks"; readme.hidden = k === "Tasks"; tabs.replaceChildren(...["Tasks", "README"].map(n => btn(n, () => pick(n), "", {role: "tab", "aria-selected": String(n === k)}))); };
    pick("Tasks");
    body = h("main", {class: "assist"}, h("div", {}, h("h2", {}, p.title), tag, tabs, tasks, readme), filesPanel(p), sidePanel(hint()));
  } else if (v.part === 2) {
    editor?.destroy(); editor = null;
    ui.diff = h("div", {class: "diff"});
    if (!ui.drafts) [ui.open, ui.drafts] = JSON.parse(sessionStorage.getItem(`swei-comment-${v.id}`) || "[null, {}]");
    ui.sendReview = btn("Submit review", tryTo(async () => { await ui.adding; if (unsent() && !await confirmBox(`${unsent()}Submit the review without it?`, "Submit without it")) return; if (!v.comments.length && !ui.commented && !await confirmBox("Submit without any comments?", "Submit")) return; await act("send_review"); }), "go");
    body = h("main", {class: "two"}, h("div", {class: "ed"}, h("div", {style: "padding:16px 22px 6px;flex:none;max-height:32%;overflow:auto;background:var(--panel);border-bottom:1px solid var(--line2)"}, h("h2", {}, p.review.title), tag, rich(p.review.context)), h("div", {class: "tab"}, h("span", {}, p.review.file), h("span", {class: "mut"}, "A colleague wants to merge this today")), ui.diff, h("div", {class: "act"}, ui.howTo = h("span", {style: "color:var(--mut)"}), h("span", {style: "margin-left:auto"}, ui.sendReview))),
      h("div", {class: "talk"}, h("h2", {}, "Interviewer"), talkPanel()));
  } else {
    const many = v.round === "live";
    const cur = p.stages[v.stage];
    body = h("main", {class: "live"}, h("div", {}, h("h2", {}, p.title), tag, stageText(cur, v.stage, many), p.stages.slice(0, v.stage).reverse().map((s, i) => h("details", {style: "margin-top:18px"}, h("summary", {class: "mut"}, `Stage ${v.stage - i}, ${v.skipped.includes(v.stage - i - 1) ? "moved on" : "finished"}`), stageText(s, v.stage - i - 1, many)))),
      editorPanel(p), h("div", {class: "talk"}, h("h2", {}, "Interviewer"), talkPanel(), ui.acts = h("div", {class: "below"}, hint(), ui.skip = btn("I'm stuck, move on", skip))));
  }
  show(head, body);
  ui.chatSeen = 0;
  if (ui.box) { if (keep) ui.box.value = keep; if (hadFocus) ui.box.focus(); }
  if (inEditor) editor?.focus();
}
function update() {
  if (v.state === "reviewing") return;
  const p = v.problems[v.current], idle = !v.busy && !v.over;
  tickClock();
  ui.hints.textContent = v.hintsUsed ? `${v.hintsUsed} hint${v.hintsUsed > 1 ? "s" : ""} used` : "";
  if (v.round !== "test") {
    drawChat(v.chat, v.replying, v.round === "design" ? "Interviewer is replying. Clock paused." : "Interviewer is replying.");
    ui.box.disabled = v.over;
    ui.warn.replaceChildren(v.trouble ? h("p", {class: "warn"}, `${v.trouble.replace(/[.\s]*$/, "")}. Prepared questions are used until it answers again.`) : v.alone ? h("p", {class: "warn"}, "No AI is here to answer you. The interviewer's questions were written in advance, so explain as if somebody listened.") : "");
    ui.acts?.querySelectorAll("button").forEach(b => b.disabled = !idle);
    if (ui.skip) ui.skip.hidden = v.finished;
  }
  if (ui.tabs) { [...ui.tabs.children].forEach((b, i) => { b.disabled = !v.opened.includes(i) && !idle; }); if (ui.predict) ui.predict.readOnly = v.over; }
  if (v.over && ui.notes) Object.values(ui.notes).forEach(t => t.readOnly = true);
  if (editor) {
    for (const e of ui.editors ? Object.values(ui.editors) : [editor]) e.lock(v.over);
    ui.run.disabled = ui.submit.disabled = ui.tryRun.disabled = !idle; if (v.finished) ui.submit.disabled = true;
    ui.tip.textContent = v.over ? "Time is up" : v.busy === "submit" ? "Running the hidden tests" : v.busy === "run" ? "Running" : v.round === "assist" ? "Submitting runs the locked tests of all three tasks" : p.submitted && v.round === "language" || v.round === "test" ? (p.submitted ? "Submitted. You can submit again, and your best one counts." : "You can read the locked tests after the test") : v.finished ? "All stages finished" : "Submitting runs the locked tests too";
    drawRun(p);
  }
  if (editor) { const o = p.own; ui.ownOut.replaceChildren(...(o ? [h("h3", {class: o.error ? "bad" : ""}, o.error ? "It stopped with an error" : "Result"), h("pre", {class: "ex"}, o.error || o.result), o.stdout && h("h3", {}, "Printed"), o.stdout && h("pre", {class: "ex"}, o.stdout)].filter(Boolean) : [])); }
  if (editor) drawStale();
  if (v.round === "review" && v.part === 2) drawDiff(p.review.diff);
  if (v.round === "assist") {
    drawAssist();
    const n = v.passed.filter(Boolean).length;
    ui.steps.textContent = v.passed.length ? `${n} of ${v.stages} tasks passed when last submitted` : `${v.stages} tasks`;
  }
}
function drawDiff(lines) {
  const locked = v.reviewSent || v.over;
  ui.sendReview.disabled = locked; ui.howTo.textContent = v.reviewSent ? "Your review is submitted. The interviewer may still ask about it." : "Click a line to comment. Put the most serious problem first.";
  const top = ui.diff.scrollTop, cls = {"+": "add", "-": "del"};
  const toLine = n => ui.diff.querySelectorAll("button.dl")[n - 1]?.focus();
  const at = [...ui.diff.querySelectorAll("button.dl")].indexOf(document.activeElement);
  const close = n => { ui.open = null; delete ui.drafts[n]; keepDrafts(); drawDiff(lines); toLine(n); };
  const form = n => {
    const t = h("textarea", {"aria-label": `Comment on line ${n}`, oninput: e => { ui.drafts[n] = e.target.value; keepDrafts(); typing(); }, maxLength: 4000, placeholder: "What is wrong, and what does it cost?"});
    t.value = ui.drafts[n] || "";
    const add = sev => () => {
      const text = t.value; close(n);
      return ui.adding = act("comment", {line: n, text, severity: sev}).then(() => { ui.commented = true; }, e => { ui.open = n; ui.drafts[n] = text; keepDrafts(); drawDiff(lines); toast(e); });
    };
    return h("div", {class: "note"}, t, h("div", {class: "below"}, btn("Must fix", add("must"), "go"), btn("Should fix", add("should")), btn("Cancel", () => close(n), "link")));
  };
  const focused = ui.diff.contains(document.activeElement) && document.activeElement.tagName === "TEXTAREA" ? document.activeElement.selectionStart : null;
  ui.diff.replaceChildren(...lines.flatMap(([m, text], i) => {
    const n = i + 1;
    return [h("button", {type: "button", class: `dl code ${cls[m] || ""}`, disabled: locked, "aria-label": `Line ${n}, ${m === "+" ? "added" : m === "-" ? "removed" : "unchanged"}: ${text}`, onclick: () => { ui.open = n; keepDrafts(); drawDiff(lines); const t = ui.diff.querySelector("textarea"); t?.parentElement.scrollIntoView({block: "nearest"}); t?.focus({preventScroll: true}); }}, h("u", {}, String(n)), h("span", {}, `${m} ${text}`)),
      ...v.comments.filter(c => c.line === n).map(c => h("div", {class: "note"}, h("b", {}, c.severity === "must" ? "Must fix. " : "Should fix. "), c.text, !locked && [" ", btn("Remove", tryTo(async () => { await act("uncomment", {id: c.id}); toLine(n); }), "link")])),
      ...(ui.open === n && !locked ? [form(n)] : [])];
  }));
  if (at >= 0) toLine(at + 1);
  ui.diff.scrollTop = top;
  if (focused !== null) { const t = ui.diff.querySelector("textarea"); t?.focus(); t?.setSelectionRange(focused, focused); }
}

// Debrief -----------------------------------------------------------------------------------
const RATE = {strong: "Strong", good: "Good", mixed: "Mixed", weak: "Weak"};
function debrief() {
  if (!ui?.debrief) {
    leave(); ui = {debrief: true, chatSeen: 0};
    ui.left = h("div", {class: "pad"});
    show(h("header", {class: `r-${v.round}`}, h("b", {}, "Debrief"), h("span", {class: "mut"}, [v.roundName, !noCode(v.round) && NAMES[v.language], `${v.minutes} minutes`].filter(Boolean).join(", ")), h("div", {class: "r"}, ui.show = btn("Show model answer", answers), btn("Save and close", tryTo(goHome)))),
      h("main", {class: "debrief"}, ui.left, h("div", {class: "talk"}, h("h2", {}, "Work through what you missed"), talkPanel(true))));
    drawReport(); poll();
  }
  const again = v.canReview && btn("Get the AI review now", () => send("retry_review"), "link");
  ui.warn.replaceChildren(v.state === "reviewing" ? h("p", {class: "warn", role: "status"}, "Getting your review. This can take a minute or two.")
    : v.trouble ? h("p", {class: "warn"}, v.trouble, " ", again || btn("Try the review again", () => send("retry_review"), "link"))
    : v.report.judged === false ? h("p", {class: "warn"}, "Tutoring needs an AI agent. ", again || "This session is saved, so you can open it again and ask for the review once an agent is available.")
    : v.alone ? h("p", {class: "warn"}, "Tutoring needs an AI agent, and none is available now.") : "");
  ui.box.disabled = v.state !== "done"; ui.box.parentElement.hidden = v.report?.judged === false || v.alone;
  drawChat(v.tutor || [], v.replying, "Tutor is replying.");
}
const took = ms => ms < 10 ? "under 10 ms" : ms < 1000 ? `${Math.round(ms)} ms` : `${(ms / 1000).toFixed(1)} s`;
const quote = x => x.quote && h("div", {class: "q"}, `“${x.quote}”`, h("span", {class: "mut"}, `  ${x.where}`));
function drawReport() {
  const r = v.report, SEEN = {yes: ["ok", "Yes"], partly: ["", "Partly"], no: ["bad", "No"], unreached: ["mut", "Not reached"]};
  const list = (title, items) => h("details", {style: "margin-top:20px"}, h("summary", {}, h("b", {}, title)), items.map((c, i) => [c.of && c.of !== items[i - 1]?.of && h("h3", {}, c.area), h("div", {class: "sc", style: "grid-template-columns:60px 1fr"}, h("span", {class: SEEN[c.seen][0]}, SEEN[c.seen][1]), h("div", {}, c.point ? inline(c.point) : [h("b", {}, inline(c.title)), ` (line${c.lines.length > 1 ? "s" : ""} ${c.lines.join(", ")}). `, inline(c.why), commented(c)], quote(c)))]));
  ui.left.replaceChildren(...[
    h("div", {style: "display:flex;align-items:baseline;gap:18px;margin-bottom:8px;flex-wrap:wrap"}, h("h1", {}, r.verdict || (r.judged === false ? "Your own review" : "No verdict")), h("span", {class: "mut"}, r.verdict ? "Our own judgement. Firms do not publish their scoring." : r.judged === false ? "" : v.tested ? "There was too little to judge." : "This question was not tested, so its model answer is unverified too.")),
    h("p", {style: "max-width:74ch"}, inline(r.summary)),
    v.finals.map((f, i) => h("div", {class: "sc"}, h("b", {}, f.label), f.kind === "explain" || f.kind === "predict" ? toldResult(f) : h("div", {}, h("span", {class: f.ok ? "ok" : f.untested || f.trouble ? "mut" : "bad"}, f.untested ? "Not tested" : f.trouble ? "Could not be tested" : f.ok ? "Passed" : f.reached === false ? "Not reached" : "Not passed"), f.total > 0 && ` ${f.passed} of ${f.total} test cases${f.slow ? ", too slow on the large input" : ""}.${f.earlier ? " This is an earlier submission, which counts because it is your best." : ""}`, f.time && h("div", {class: "mut"}, `Largest input: your code ${f.time.mine == null ? "did not finish in time" : took(f.time.mine)}, model answer ${took(f.time.model)}.`), f.trouble && ` ${f.trouble}`, f.fatal && h("pre", {class: "q"}, f.fatal), f.fail && h("pre", {class: "q"}, `${f.fail}\n\nYour answer: ${f.error || lit(f.got)}`), !f.untested && !f.trouble && everyTest(i)))),
    r.work && h("div", {class: "sc"}, h("b", {}, "The assistant"), h("div", {}, r.work)),
    r.judged === false && selfReview(r),
    r.ratings.filter(x => r.judged !== false || x.rating).map(x => h("div", {class: "sc"}, h("b", {}, x.area, h("span", {class: "rate"}, RATE[x.rating] || "Not judged")), h("div", {}, inline(x.finding), quote(x)))),
    r.misses.length > 0 && [h("h2", {style: "margin-top:24px"}, "Practise next"), r.misses.map(m => h("div", {class: "item"}, h("b", {}, m.topic), inline(m.what)))],
    r.judged !== false && r.issues && list("Problems planted in the change", r.issues),
    r.judged !== false && r.checklist.length > 0 && list("What a strong candidate does", r.checklist),
    r.dropped > 0 && h("p", {class: "mut", style: "margin-top:18px"}, `${r.dropped} finding${r.dropped > 1 ? "s were" : " was"} removed because the quote was not in your words.`),
    ui.answer = h("div", {}),
  ].flat(3).filter(Boolean));
}
/** The result of a short question without tests. */
function toldResult(f) {
  if (f.reached === false) return h("div", {}, h("span", {class: "mut"}, "Not opened"));
  if (f.kind === "explain") return h("div", {}, h("span", {class: "mut"}, v.report.judged === false ? "Tick your points below." : "See the points below."));
  return h("div", {}, h("span", {class: f.ok ? "ok" : "bad"}, f.ok ? "Right" : f.said.trim() ? "Not right" : "No answer"), !f.ok && [f.said.trim() && [h("h3", {}, "You said"), h("pre", {class: "q"}, f.said)], h("h3", {}, "It prints"), h("pre", {class: "q"}, f.output)]);
}
/** All tests of one result, also the ones that were locked. Your code runs again to show what it does with each. */
function everyTest(n) {
  const box = h("div", {role: "status"});
  const draw = d => {
    const all = d.groups.flatMap(g => g.cases);
    const items = d.groups.map(g => ({name: g.name, state: g.state, detail: () => {
      if (g.cases.length === 1) return caseDetail(g.cases[0]);
      const all = g.cases.map((c, i) => ({...c, n: i + 1})), order = [...all.filter(c => !["passed", "not run"].includes(c.state)), ...all.filter(c => ["passed", "not run"].includes(c.state))];
      return [h("p", {class: "mut"}, `${all.length} cases, ${all.filter(c => c.state === "passed").length} passed.`), order.map((c, i) => h("details", {class: "case", open: i === 0}, h("summary", {class: "res"}, h("span", {class: ENDED[c.state][0]}, ENDED[c.state][2]), h("span", {}, `Case ${c.n}`)), caseDetail(c)))];
    }}));
    box.replaceChildren(...[!d.ran && h("p", {class: "mut"}, "You did not reach this part, so your code was not run."), d.ran && (all.length !== v.finals[n].total || all.filter(c => c.state === "passed").length !== v.finals[n].passed) && h("p", {class: "mut"}, "Your code ran again just now, and this run did not come out exactly like the one that was graded. Your result stays as it was."), d.fatal && h("pre", {class: "fatal"}, d.fatal), testList(items, firstBad(items))].filter(Boolean));
  };
  const load = async () => { box.replaceChildren(h("p", {class: "mut"}, "Running your code on every test.")); try { draw(await call(`/api/tests?n=${n}&id=${v.id}`)); } catch (e) { box.replaceChildren(h("p", {class: "mut"}, e.message), btn("Try again", load)); } };
  let asked = false;
  return h("details", {class: "every", ontoggle: e => { if (e.target.open && !asked) { asked = true; load(); } }}, h("summary", {}, "See every test, also the locked ones"), box);
}
const commented = x => v.comments.filter(c => x.lines.includes(c.line)).map(c => h("div", {class: "q"}, h("b", {}, `Your comment on line ${c.line}. `), c.text));
/** The points the agent would have judged, for the candidate to tick. */
function selfReview(r) {
  const all = [...r.checklist.map(c => h("span", {}, inline(c.point))), ...(r.issues || []).map(x => h("span", {}, h("b", {}, inline(x.title)), ` (line${x.lines.length > 1 ? "s" : ""} ${x.lines.join(", ")}). `, inline(x.why), commented(x)))];
  const boxes = all.map((_, i) => h("input", {type: "checkbox", checked: !!v.self?.[i]}));
  const row = i => h("label", {class: "tick"}, boxes[i], all[i]);
  const said = h("span", {class: "mut", role: "status"}, v.self ? "Saved" : "");
  boxes.forEach(b => b.onchange = () => { said.textContent = "Your ticks are kept. Save when you are finished."; send("self_review", {marks: boxes.map(b => b.checked), draft: true}); });
  const n = r.checklist.length;
  return h("section", {style: "margin-top:20px"}, h("h2", {}, "Tick what you really did"), h("p", {class: "mut"}, "Open the model answer first and compare it with your own work. What you leave open comes back in later sessions."), v.unreached != null && h("p", {class: "mut"}, `You did not reach stage ${v.unreached + 1}, so some of these points may be about work you never saw.`),
    r.checklist.map((c, i) => [c.of && c.of !== r.checklist[i - 1]?.of && h("h3", {}, c.area), row(i)]), r.issues?.length > 0 && [h("h3", {}, "Problems planted in the change that you found"), r.issues.map((_, i) => row(n + i))],
    h("div", {class: "below", style: "align-items:center"}, btn("Save my review", tryTo(async () => { await act("self_review", {marks: boxes.map(b => b.checked)}); const open = boxes.filter(b => !b.checked).length; said.textContent = open ? `Saved. ${open} point${open > 1 ? "s" : ""} will come back.` : "Saved"; }), "go"), said));
}
const diffText = s => h("div", {class: "diff"}, s.split("\n").filter(x => !x.startsWith("--- ")).map(x => x.startsWith("+++ ") ? h("b", {class: "fname"}, x.slice(4)) : x.startsWith("@@") ? h("div", {class: "dl code gap"}, h("span", {}, "⋯")) : h("div", {class: `dl code ${{"+": "add", "-": "del"}[x[0]] || ""}`}, h("span", {}, `${x[0] || " "} ${x.slice(1)}`))));
const pair = (mine, model) => h("div", {class: "pair"}, h("div", {}, h("h3", {}, mine[0]), mine[1]), h("div", {}, h("h3", {}, model[0]), model[1]));
const answers = tryTo(async () => {
  const all = await call("/api/answers");
  ui.answer.replaceChildren(...all.map(a => h("section", {class: "ans"}, h("h2", {}, `Model answer: ${a.title}`), !a.verified && h("p", {class: "warn"}, "Unverified. This answer never passed our checks."), ...(v.round === "design" ? [pair(["Your notes", h("pre", {}, a.mine)], ["Model design", rich(a.text.replace(/^\s*#\s.*\n/, ""))])]
    : a.kind === "explain" || a.kind === "predict" ? [a.shown && h("pre", {}, a.shown), a.kind === "explain" && a.mine && [h("h3", {}, "You said"), h("div", {class: "q said"}, a.mine), !/^\s*#/.test(a.text) && h("h3", {}, "A model answer")], rich(a.text.replace(/^\s*#\s.*\n/, "")), a.kind === "predict" && pair(["You said", h("pre", {}, a.mine || "Nothing.")], ["It prints", h("pre", {}, a.output)])]
    : [rich(a.text.replace(/^\s*#\s.*\n/, "")), v.round === "assist" ? pair(["What you changed", a.mine ? diffText(a.mine) : h("p", {class: "mut"}, "Nothing.")], ["What the model changes", diffText(a.code)]) : pair([v.finals.some(f => f.earlier) ? "Your code that counted" : "Your code", h("pre", {}, a.mine)], ["Model code", h("pre", {}, a.code)])]), a.fixed && [h("h3", {}, "The change, corrected"), h("pre", {}, a.fixed)])));
  ui.show.disabled = true; ui.answer.scrollIntoView({block: "start"});
});

if (!key) show(h("p", {class: "wait"}, "Open this page with the address your agent printed. It holds a secret that keeps other sites out."));
else goHome(true).catch(e => show(h("p", {class: "wait"}, e.message)));
