// Builds the browser version into browser/dist from the Flask app's own templates, CSS, scripts and seed data.
import { execFileSync } from "node:child_process";
import { cpSync, mkdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { createHash } from "node:crypto";
import path from "node:path";
import { fileURLToPath } from "node:url";
import nunjucks from "nunjucks";

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.dirname(here);
const dist = path.join(here, "dist");
const read = (...p) => readFileSync(path.join(root, ...p), "utf8").replace(/\r\n/g, "\n");
const python = process.env.PYTHON || path.join(root, ".venv", process.platform === "win32" ? "Scripts/python.exe" : "bin/python");

// Swap the parts that differ. Each must be found exactly once, so a template change can't slip by.
function swap(src, name, pairs) {
  for (const [from, to] of pairs) {
    if (src.split(from).length !== 2) throw new Error(`${name}: expected once: ${from.slice(0, 80)}`);
    src = src.replace(from, () => to);
  }
  return src;
}
function cut(src, name, start, end) {
  if (src.split(start).length !== 2) throw new Error(`${name}: expected once: ${start}`);
  const i = src.indexOf(start);
  return src.slice(0, i) + src.slice(src.indexOf(end, i) + end.length);
}

const names = ["layouts/base.html", "macros.html", "_match_tabs.html", "_student_switcher.html", "choose_student.html",
  "index.html", "deck.html", "likes.html", "match.html", "group.html", "settings.html", "students.html",
  "student_form.html", "complexes.html", "complex_detail.html", "floor_plans.html", "map.html", "page-404.html"];
const edits = {
  "layouts/base.html": (s) => swap(s.replaceAll('"/static/mark.svg"', '"mark.svg"'), "base", [
    ["so confirm them with each Complex</p>", 'so confirm them with each Complex<br>This demo runs in your browser and keeps your swipes there. <a href="https://github.com/josephnguyen010-prog/hokie-house-swiper">See the Flask and MySQL app on GitHub</a></p>'],
    ["{% with messages = ", "{% set messages = "],
    ["{% endwith %}", ""],
  ]),
  "complexes.html": (s) => swap(cut(s, "complexes", "<a class=\"btn btn-primary\" href=\"{{ url_for('complex_new')", "</a>"), "complexes", [
    ["{% set ns = namespace(last=None) %}", ""],
    ["{% if c.commute != ns.last %}{% set ns.last = c.commute %}", "{% if c.starts_group %}"],
    ["plans.get(c.complex_id, [])[:4]", "c.plans|head(4)"],
  ]),
  "complex_detail.html": (s) => {
    s = cut(s, "detail", '<div class="head-actions">', "</div>");
    s = cut(s, "detail", "<a class=\"btn btn-quiet\" href=\"{{ url_for('floor_plan_new'", "</a>");
    return cut(s, "detail", '<div class="tile-actions">', "</div>");
  },
  "floor_plans.html": (s) => cut(cut(s, "plans", "<a class=\"btn btn-primary\" href=\"{{ url_for('floor_plan_new')", "</a>"), "plans", '<div class="tile-actions">', "</div>"),
  "map.html": (s) => swap(s, "map", [
    ["<a href=\"{{ url_for('complex_edit', complex_id=c.complex_id) }}\">{{ c.name }}</a>", "{{ c.name }}"],
    [" Add a location to place {{ 'it' if unmapped|length == 1 else 'them' }}.", ""],
  ]),
};

const env = new nunjucks.Environment(null, { autoescape: true });
for (const f of ["money", "baths", "distance", "format", "tojson", "head"]) env.addFilter(f, () => "");
const templates = names.map((name) => {
  let src = read("app/templates", name);
  if (edits[name]) src = edits[name](src);
  // Nunjucks has no ** or slices: url_for merges plain objects, and head(n) stands in for [:n].
  src = src.replace(/\*\*/g, "").replace(/\[:(\d+)\]/g, "|head($1)");
  return nunjucks.precompileString(src, { name, env });
}).join("\n");

const data = execFileSync(python, [path.join(here, "export_data.py")], { encoding: "utf8", maxBuffer: 1 << 26 });
JSON.parse(data);

rmSync(dist, { recursive: true, force: true });
mkdirSync(path.join(dist, "js"), { recursive: true });
mkdirSync(path.join(dist, "css"));
const version = createHash("sha256");
const put = (file, text) => { version.update(text); writeFileSync(path.join(dist, file), text); };
put("js/nunjucks-slim.min.js", readFileSync(path.join(here, "node_modules/nunjucks/browser/nunjucks-slim.min.js"), "utf8"));
put("js/templates.js", templates);
put("js/data.js", `window.HOKIE_DATA=${data.replace(/\u2028|\u2029/g, "")};`);
put("js/app.js", readFileSync(path.join(here, "app.js"), "utf8"));
for (const f of ["nav.js", "swipe.js", "map.js"]) put(`js/${f}`, read("app/static/js", f));
put("css/hokie.css", read("app/static/css/hokie.css"));
cpSync(path.join(root, "app/static/mark.svg"), path.join(dist, "mark.svg"));
writeFileSync(path.join(dist, "index.html"),
  readFileSync(path.join(here, "shell.html"), "utf8").replaceAll("VERSION", version.digest("hex").slice(0, 10)));
console.log("Built browser/dist");
