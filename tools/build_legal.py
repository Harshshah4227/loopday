"""
Build the legal and support pages from content/legal/*.md (no dependencies, Python 3 only).

Each page is written to <slug>/index.html, so onloopday.com/privacy-policy, /terms-of-service, /refund-policy and
/support keep the exact paths the App Store listing links to. Links between pages are relative, so the pages also
work on the GitHub Pages preview under /loopday/.

Run from the site root:  python3 tools/build_legal.py   (then ./bump.sh, which also stamps these pages)
"""
import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "content" / "legal"

PAGES = {
    "privacy-policy": "Privacy Policy",
    "terms-of-service": "Terms of Service",
    "refund-policy": "Refund Policy",
}
EMAIL = "hello@onloopday.com"
STORE = "https://apps.apple.com/us/app/loopday/id6754866075"


def inline(text):
    t = html.escape(text, quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"\[(.+?)\]\(/([a-z-]+)\)", r'<a href="../\2/">\1</a>', t)
    t = re.sub(r"\[(.+?)\]\((https?://[^)]+)\)", r'<a href="\2">\1</a>', t)
    t = t.replace(EMAIL, f'<a href="mailto:{EMAIL}">{EMAIL}</a>')
    t = t.replace("reportaproblem.apple.com", '<a href="https://reportaproblem.apple.com">reportaproblem.apple.com</a>')
    return t


def md_to_html(md):
    """Headings (##, ###), paragraphs, bullet lists (one nested level), numbered lists, bold and links."""
    out, lines, i = [], md.strip().splitlines(), 0

    def list_block(start, ordered):
        nonlocal i
        tag = "ol" if ordered else "ul"
        pat = r"^\d+\.\s+" if ordered else r"^-\s+"
        items = []
        while i < len(lines) and (re.match(pat, lines[i]) or lines[i].startswith("  - ")):
            if lines[i].startswith("  - "):
                sub = []
                while i < len(lines) and lines[i].startswith("  - "):
                    sub.append(f"<li>{inline(lines[i][4:])}</li>")
                    i += 1
                items[-1] = items[-1].replace("</li>", f"<ul>{''.join(sub)}</ul></li>")
                continue
            items.append(f"<li>{inline(re.sub(pat, '', lines[i]))}</li>")
            i += 1
        out.append(f"<{tag}>{''.join(items)}</{tag}>")

    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
        elif line.startswith("### "):
            out.append(f"<h3>{inline(line[4:])}</h3>"); i += 1
        elif line.startswith("## "):
            out.append(f"<h2>{inline(line[3:])}</h2>"); i += 1
        elif re.match(r"^-\s+", line):
            list_block(i, False)
        elif re.match(r"^\d+\.\s+", line):
            list_block(i, True)
        else:
            para = []
            while i < len(lines) and lines[i].strip() and not re.match(r"^(#{2,3} |-\s|\d+\.\s)", lines[i]):
                para.append(lines[i].strip()); i += 1
            out.append(f"<p>{inline(' '.join(para))}</p>")
    return "\n".join(out)


def page(slug, title, body, lede=""):
    links = [("support", "Support"), ("privacy-policy", "Privacy"), ("terms-of-service", "Terms"), ("refund-policy", "Refunds")]
    current = ' aria-current="page"'
    foot = "\n    ".join(
        f'<a href="../{s}/"{current if s == slug else ""}>{n}</a>' for s, n in links
    )
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title} | Loopday</title>
<meta name="description" content="{html.escape(title)} for Loopday, personalized workouts for iPhone.">
<meta name="robots" content="noindex">
<meta name="theme-color" content="#1d1e23">
<link rel="icon" type="image/png" href="../assets/img/favicon.png">
<link rel="apple-touch-icon" href="../assets/img/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:opsz,wght@14..32,400;14..32,500;14..32,600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../styles.css">
</head>
<body class="page-legal">

<header class="nav">
  <a class="nav__brand" href="../" aria-label="Loopday home">Loopday</a>
  <a class="nav__cta" href="{STORE}">Download</a>
</header>

<main class="legal wrap">
  <header class="legal__head">
    <h1 class="h1">{title}</h1>
    {f'<p class="legal__lede">{lede}</p>' if lede else ''}
  </header>
  <article class="legal__body">
{body}
  </article>
</main>

<footer class="foot wrap">
  <a class="foot__brand" href="../">Loopday</a>
  <nav aria-label="Legal">
    {foot}
  </nav>
  <span class="foot__legal">© 2026 Loopday Labs Private Limited</span>
</footer>

</body>
</html>
"""


SUPPORT = f"""<section class="support-card">
  <p class="eyebrow">Email</p>
  <a class="support-card__email" href="mailto:{EMAIL}">{EMAIL}</a>
  <p>Include the email address on your Loopday account so we can find it. You can also reach us through support chat in the app.</p>
</section>
<h2>Quick answers</h2>
<h3>Cancel your subscription</h3>
<p>Open the iPhone Settings app, tap <strong>your name</strong>, then <strong>Subscriptions</strong>, choose Loopday and tap <strong>Cancel Subscription</strong>. Cancel at least 24 hours before the current period ends to avoid the next charge. Deleting the app or your account does not cancel the subscription.</p>
<h3>Ask for a refund</h3>
<p>Apple handles payments and refunds. Go to <a href="https://reportaproblem.apple.com">reportaproblem.apple.com</a>, choose <strong>Request a refund</strong> and select your Loopday purchase. Our <a href="../refund-policy/">Refund Policy</a> has the details.</p>
<h3>Delete your account</h3>
<p>In the app, go to <strong>Settings, Profile, Delete account</strong>. Our <a href="../privacy-policy/">Privacy Policy</a> explains what happens to your data.</p>
<h3>Apple Health access</h3>
<p>Connecting Apple Health is optional. To change what Loopday can read, open the iPhone Settings app and go to <strong>Health, Data Access &amp; Devices, Loopday</strong>.</p>
"""


def main():
    for slug, title in PAGES.items():
        md = (SRC / f"{slug}.md").read_text()
        m = re.match(r"\*\*Effective date:\*\*\s*(.+)", md)
        lede = f"Effective {m.group(1).strip()}" if m else ""
        if m:
            md = md[m.end():]
        out = ROOT / slug / "index.html"
        out.parent.mkdir(exist_ok=True)
        out.write_text(page(slug, title, md_to_html(md), lede))
        print("wrote", out.relative_to(ROOT))
    out = ROOT / "support" / "index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(page("support", "Support", SUPPORT, "Questions, feedback or a problem with your subscription? We are here to help."))
    print("wrote", out.relative_to(ROOT))


if __name__ == "__main__":
    main()
