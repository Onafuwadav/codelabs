#!/usr/bin/env python3
# Builds the codelabs site from a codelab README: one page per codelab with a step list and Back/Next.
# Usage: python3 build.py <path to clearsweep/codelab/README.md>   (writes clearsweep/index.html and index.html)
import html
import pathlib
import re
import sys

import markdown

REPO = "https://github.com/Onafuwadav/clearsweep"
BLOB = REPO + "/blob/main/"
TREE = REPO + "/tree/main/"

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#1a73e8">
<title>{title}</title>
<style>
:root {{ --blue:#1a73e8; --ink:#202124; --muted:#5f6368; --line:#dadce0; --bg:#f8f9fa; --code:#f1f3f4; }}
* {{ box-sizing:border-box; }}
html, body {{ margin:0; height:100%; }}
body {{ font:16px/1.6 -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; color:var(--ink); background:var(--bg); }}
header {{ position:fixed; top:0; left:0; right:0; height:64px; background:#fff; border-bottom:1px solid var(--line);
  display:flex; align-items:center; gap:16px; padding:0 24px; z-index:3; }}
header h1 {{ font-size:20px; font-weight:500; margin:0; flex:1; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }}
header a.repo {{ color:var(--blue); text-decoration:none; font-size:14px; }}
#menu {{ display:none; background:none; border:0; font-size:24px; cursor:pointer; }}
nav {{ position:fixed; top:64px; bottom:0; left:0; width:300px; overflow-y:auto; background:#fff; border-right:1px solid var(--line); padding:12px 0; z-index:2; }}
nav .time {{ padding:4px 24px 12px; color:var(--muted); font-size:14px; }}
nav ol {{ list-style:none; margin:0; padding:0; counter-reset:s; }}
nav li a {{ display:flex; gap:12px; align-items:flex-start; padding:10px 24px; color:var(--ink); text-decoration:none; font-size:14px; }}
nav li a::before {{ counter-increment:s; content:counter(s); flex:0 0 24px; height:24px; border-radius:50%; background:var(--line);
  color:#fff; font-size:12px; display:flex; align-items:center; justify-content:center; }}
nav li a.done::before {{ background:var(--blue); }}
nav li a.on {{ background:#e8f0fe; font-weight:600; }}
nav li a.on::before {{ background:var(--blue); }}
main {{ margin:64px 0 0 300px; padding:32px 24px 120px; }}
.card {{ max-width:860px; margin:0 auto; background:#fff; border:1px solid var(--line); border-radius:8px; padding:32px 40px; }}
.step {{ display:none; }} .step.on {{ display:block; }}
.step h2 {{ margin-top:0; font-size:26px; font-weight:500; }}
.step h3 {{ font-size:18px; margin-top:28px; }}
pre {{ background:var(--code); border-radius:6px; padding:14px 16px; overflow-x:auto; font-size:13.5px; line-height:1.5; }}
code {{ font-family:"Roboto Mono", Consolas, Menlo, monospace; background:var(--code); padding:1px 4px; border-radius:3px; font-size:0.92em; }}
pre code {{ background:none; padding:0; }}
a {{ color:var(--blue); }}
table {{ border-collapse:collapse; margin:16px 0; }} th, td {{ border:1px solid var(--line); padding:6px 10px; text-align:left; }}
blockquote {{ margin:16px 0; padding:8px 16px; border-left:4px solid var(--blue); background:#e8f0fe; }}
footer {{ position:fixed; bottom:0; left:300px; right:0; background:#fff; border-top:1px solid var(--line);
  display:flex; justify-content:space-between; padding:12px 24px; z-index:2; }}
footer button {{ font:inherit; font-size:15px; padding:8px 20px; border-radius:4px; cursor:pointer; border:1px solid var(--line); background:#fff; color:var(--blue); }}
footer button.next {{ background:var(--blue); color:#fff; border-color:var(--blue); }}
footer button[disabled] {{ visibility:hidden; }}
@media (max-width:900px) {{
  #menu {{ display:block; }} nav {{ transform:translateX(-100%); transition:transform .2s; }} nav.open {{ transform:none; }}
  main {{ margin-left:0; padding:16px 8px 100px; }} .card {{ padding:20px; }} footer {{ left:0; }}
}}
</style>
</head>
<body>
<header>
  <button id="menu" aria-label="Steps">&#9776;</button>
  <h1>{title}</h1>
  <a class="repo" href="{repo}">View the ClearSweep repository</a>
</header>
<nav id="nav">
  <div class="time">About {minutes} minutes</div>
  <ol>{navitems}</ol>
</nav>
<main><div class="card">{steps}</div></main>
<footer><button class="back" id="back">Back</button><button class="next" id="next">Next</button></footer>
<script>
(function () {{
  var steps = document.querySelectorAll('.step'), links = document.querySelectorAll('nav li a');
  var n = steps.length;
  function show(i) {{
    i = Math.max(0, Math.min(n - 1, i));
    for (var k = 0; k < n; k++) {{
      steps[k].classList.toggle('on', k === i);
      links[k].classList.toggle('on', k === i);
      links[k].classList.toggle('done', k < i);
    }}
    document.getElementById('back').disabled = i === 0;
    var next = document.getElementById('next');
    next.textContent = i === n - 1 ? 'Done' : 'Next';
    next.disabled = i === n - 1;
    if (location.hash !== '#' + i) history.replaceState(null, '', '#' + i);
    window.scrollTo(0, 0);
    document.getElementById('nav').classList.remove('open');
  }}
  function current() {{ var v = parseInt(location.hash.slice(1), 10); return isNaN(v) ? 0 : v; }}
  for (var k = 0; k < n; k++) (function (k) {{
    links[k].addEventListener('click', function (e) {{ e.preventDefault(); show(k); }});
  }})(k);
  document.getElementById('back').onclick = function () {{ show(current() - 1); }};
  document.getElementById('next').onclick = function () {{ show(current() + 1); }};
  document.getElementById('menu').onclick = function () {{ document.getElementById('nav').classList.toggle('open'); }};
  document.addEventListener('keydown', function (e) {{
    if (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA') return;
    if (e.key === 'ArrowRight') show(current() + 1);
    if (e.key === 'ArrowLeft') show(current() - 1);
  }});
  window.addEventListener('hashchange', function () {{ show(current()); }});
  show(current());
}})();
</script>
</body>
</html>
"""

INDEX = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Codelabs</title>
<style>
body {{ font:16px/1.6 -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; color:#202124; background:#f8f9fa; margin:0; }}
.wrap {{ max-width:860px; margin:48px auto; padding:0 16px; }}
h1 {{ font-weight:500; }}
a.card {{ display:block; background:#fff; border:1px solid #dadce0; border-radius:8px; padding:20px 24px; color:inherit; text-decoration:none; }}
a.card:hover {{ border-color:#1a73e8; }}
a.card h2 {{ margin:0 0 6px; font-size:20px; font-weight:500; color:#1a73e8; }}
a.card p {{ margin:0; color:#5f6368; }}
</style></head>
<body><div class="wrap">
<h1>Codelabs</h1>
<a class="card" href="clearsweep/"><h2>{title}</h2><p>{summary} About {minutes} minutes.</p></a>
</div></body></html>
"""


# A relative link from codelab/README.md -> the same file or folder on GitHub; other links unchanged.
def fix_link(url):
    if re.match(r"^(https?:|mailto:|#)", url):
        return url
    path, _, frag = url.partition("#")
    target = (pathlib.PurePosixPath("codelab") / path)
    parts = []
    for p in target.parts:
        if p == "..":
            if parts:
                parts.pop()
        elif p != ".":
            parts.append(p)
    full = "/".join(parts)
    base = TREE if (full.endswith("/") or "." not in parts[-1]) else BLOB
    return base + full + ("#" + frag if frag else "")


# README text -> (title, intro markdown, [(step title, step markdown)]), split on "## " outside code.
def split(text):
    lines = text.splitlines()
    title, intro, steps, cur, fence = "", [], [], None, False
    for line in lines:
        if line.startswith("```"):
            fence = not fence
        if not fence and line.startswith("# ") and not title:
            title = line[2:].strip()
            continue
        if not fence and line.startswith("## "):
            cur = [line[3:].strip(), []]
            steps.append(cur)
            continue
        (cur[1] if cur else intro).append(line)
    return title, "\n".join(intro).strip(), [(t, "\n".join(b).strip()) for t, b in steps]


# Markdown -> HTML with fenced code and tables, links pointed at GitHub.
def render(md):
    out = markdown.markdown(md, extensions=["fenced_code", "tables"])
    # A cited source span such as <code>codelab/message.c:24-41</code> links to those lines on GitHub.
    out = re.sub(r"<p><code>([\w./-]+\.[a-z]+):(\d+)(?:-(\d+))?</code></p>",
                 lambda m: '<p><a href="%s%s#L%s%s"><code>%s</code></a></p>' % (
                     BLOB, m.group(1), m.group(2), ("-L" + m.group(3)) if m.group(3) else "", m.group(0)[9:-11]),
                 out)
    return re.sub(r'href="([^"]+)"', lambda m: 'href="%s"' % html.escape(fix_link(html.unescape(m.group(1)))), out)


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: build.py <path to codelab/README.md>")
    text = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")
    title, intro, steps = split(text)
    if not title or not steps:
        sys.exit("build.py: the README needs a '# ' title and '## ' steps")
    pages = [("Overview", intro)] + steps
    navitems = "".join('<li><a href="#%d">%s</a></li>' % (i, html.escape(t)) for i, (t, _) in enumerate(pages))
    body = "".join('<section class="step"><h2>%s</h2>%s</section>' % (html.escape(t), render(b))
                   for t, b in pages)
    minutes = 30
    out = pathlib.Path(__file__).resolve().parent
    (out / "clearsweep").mkdir(exist_ok=True)
    (out / "clearsweep" / "index.html").write_text(
        PAGE.format(title=html.escape(title), repo=REPO, minutes=minutes, navitems=navitems, steps=body),
        encoding="utf-8")
    first = re.sub(r"\s+", " ", intro.split("\n\n")[0]).strip()
    summary = html.escape(re.sub(r"[`*]", "", first))
    (out / "index.html").write_text(INDEX.format(title=html.escape(title), summary=summary, minutes=minutes),
                                    encoding="utf-8")
    print("wrote index.html and clearsweep/index.html (%d steps)" % len(pages))


if __name__ == "__main__":
    main()
