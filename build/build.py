"""Builds the GitHub profile (README + SVG artwork) in the portfolio's look:
white paper, navy ink, marigold accent, Fraunces headings, Figtree text.
Text is drawn as paths, so it renders the same everywhere GitHub shows it."""
import colorsys
import pathlib
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

ROOT = pathlib.Path(__file__).parent
OUT = ROOT.parent
(OUT / "assets").mkdir(parents=True, exist_ok=True)

FONTS = {k: TTFont(ROOT / "fonts" / f"{v}.ttf") for k, v in
         {"serif": "Fraunces_wght_600", "r": "Figtree_wght_400", "s": "Figtree_wght_600"}.items()}

NAVY, NAVY2, LINE = "#12233b", "#1a2f4e", "#35496b"
CREAM, MUTE, GOLD, INK, BODY = "#faf8f4", "#b9c4d8", "#fab340", "#111b2c", "#4d586b"


def width(s, font, size):
    f = FONTS[font]
    cmap, hmtx = f.getBestCmap(), f["hmtx"]
    return sum(hmtx[cmap.get(ord(c), ".notdef")][0] for c in s) * size / f["head"].unitsPerEm


def text(s, x, y, size, fill, font="r", anchor="start"):
    f = FONTS[font]
    cmap, hmtx, glyphs = f.getBestCmap(), f["hmtx"], f.getGlyphSet()
    k = size / f["head"].unitsPerEm
    if anchor != "start":
        x -= width(s, font, size) * (0.5 if anchor == "middle" else 1)
    out, adv = [], 0
    for c in s:
        name = cmap.get(ord(c), ".notdef")
        pen = SVGPathPen(glyphs)
        glyphs[name].draw(pen)
        d = pen.getCommands()
        if d:
            out.append(f'<path transform="translate({x + adv * k:.1f} {y}) scale({k:.4f} {-k:.4f})" d="{d}"/>')
        adv += hmtx[name][0]
    return f'<g fill="{fill}">{"".join(out)}</g>'


def wrap(s, font, size, limit):
    lines, cur = [], ""
    for word in s.split():
        trial = f"{cur} {word}".strip()
        if cur and width(trial, font, size) > limit:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    return lines + [cur]


def svg(name, w, h, body, label, style=""):
    css = f"<style>{style}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>"
    (OUT / "assets" / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-label="{label}">{css}{body}</svg>\n')


# Hero: headline on the left, the portfolio's system diagram on the right.
def hero():
    b = [f'<rect width="1200" height="420" rx="20" fill="{NAVY}"/>']
    b.append(f'<rect x="56" y="52" width="232" height="36" rx="18" fill="{NAVY2}" stroke="{LINE}"/>'
             f'<circle class="pulse" cx="78" cy="70" r="6" fill="{GOLD}"/>')
    b.append(text("Open to remote roles", 94, 76, 17, CREAM, "s"))
    for i, line in enumerate(["I turn AI agents into", "a delivery pipeline", "you can trust."]):
        b.append(text(line, 54, 170 + i * 62, 54, GOLD if i == 2 else CREAM, "serif"))
    b.append(text("Raheel Butt, Associate Architect at Pikes Soft", 56, 354, 21, CREAM, "s"))
    b.append(text("Lahore, Pakistan (UTC+5)", 56, 384, 18, MUTE))
    nodes = [("Ticket", "Triage first"), ("Planner", "Plan, then check it"), ("Build agent", "State on disk"),
             ("Gates", "Checks must pass"), ("Reviewer", "Unbiased review"), ("Release", "Merge and accept")]
    pos = [(672, 62), (920, 62), (920, 176), (672, 176), (672, 290), (920, 290)]
    path = "M780 100 H1028 V214 H780 V328 H1028"
    b.append(f'<path d="{path}" fill="none" stroke="{LINE}" stroke-width="2"/>'
             f'<path class="flow" d="{path}" fill="none" stroke="{GOLD}" stroke-width="3" stroke-linecap="round"/>')
    for i, ((x, y), (t, sub)) in enumerate(zip(pos, nodes)):
        b.append(f'<rect x="{x}" y="{y}" width="216" height="76" rx="12" fill="{NAVY2}" stroke="{LINE}"/>')
        b.append(text(t, x + 108, y + 34, 20, CREAM, "s", "middle"))
        b.append(text(sub, x + 108, y + 58, 14, MUTE, "r", "middle"))
    svg("hero.svg", 1200, 420, "".join(b),
        "Raheel Butt, Associate Architect at Pikes Soft, open to remote roles. I turn AI agents into a delivery pipeline you can trust.",
        ".flow{stroke-dasharray:44 1400;animation:run 6s linear infinite}@keyframes run{from{stroke-dashoffset:44}to{stroke-dashoffset:-800}}"
        ".pulse{animation:p 2s ease-in-out infinite}@keyframes p{50%{opacity:.35}}")


def metrics():
    items = [("7+", "years building software"), ("99.9%", "uptime on payment flows"),
             ("~70%", "shorter release cycles"), ("$100K+", "processed by a platform I led")]
    b = []
    for i, (v, label) in enumerate(items):
        x = i * 303
        b.append(f'<rect x="{x + 1}" y="1" width="289" height="128" rx="16" fill="{CREAM}" stroke="#e6dfd2"/>')
        b.append(f'<rect x="{x + 26}" y="22" width="36" height="5" rx="2.5" fill="{GOLD}"/>')
        b.append(text(v, x + 24, 80, 46, NAVY, "serif"))
        b.append(text(label, x + 26, 108, 17, BODY))
    svg("metrics.svg", 1200, 130, "".join(b), ", ".join(f"{v} {l}" for v, l in items))


def button(name, label, primary=False):
    w = round(width(label, "s", 16) + 48)
    fill, ink, stroke = (GOLD, INK, GOLD) if primary else (NAVY, CREAM, LINE)
    svg(f"btn-{name}.svg", w, 42,
        f'<rect x="1" y="1" width="{w - 2}" height="40" rx="10" fill="{fill}" stroke="{stroke}"/>'
        + text(label, w / 2, 27, 16, ink, "s", "middle"), label)


def hsl(h, s, l):
    r, g, b = colorsys.hls_to_rgb(h / 360, l, s)
    return "#%02x%02x%02x" % (round(r * 255), round(g * 255), round(b * 255))


PROJECTS = [
    ("ai-saas-platform", 285, "Multi-tenant AI SaaS Platform", "AI engineering",
     "An AI product for businesses, in development. Details stay private until launch.",
     ["Web app", "API", "Adapters", "AI providers"]),
    ("ticket-to-release", 262, "Ticket-to-Release for AI Agents", "AI engineering",
     "A Claude Code plugin that carries a tracker ticket all the way to accepted work.",
     ["Triage", "Plan", "Build", "Review", "Release"]),
    ("aws-delivery", 22, "AWS CI/CD and Security Automation", "DevOps",
     "A Claude Code skill that provisions AWS and ships Node.js apps safely.",
     ["Commit", "Pipeline", "SSM", "EC2", "Alarms"]),
    ("digital-gifting", 345, "Digital Gifting Platform", "Fintech and e-commerce",
     "Send, receive and track digital gifts in real time, with real money behind each one.",
     ["Mobile app", "API", "SQS", "Lambda", "Stripe"]),
    ("real-estate-crm", 168, "Real Estate CRM", "Real estate",
     "A brokerage CRM covering leads, listings, viewings, attendance and leave.",
     ["Lead", "Routing", "Agent", "Viewing", "Portals"]),
    ("discovery-town", 100, "Discovery Town Booking Platform", "Booking and events",
     "Bookings, memberships, waivers and shop sales for a family play venue.",
     ["Customer", "Booking", "Payment", "Admin"]),
    ("maas-ubuntu", 12, "MaaS Ubuntu Server Provisioning", "DevOps",
     "Bootstraps a new server and installs an OS and applications on it, like launching an EC2 instance.",
     ["Order", "Payment", "Queue", "MAAS", "Server"]),
    ("hospital-operations", 205, "Hospital Operations Platform", "Healthcare",
     "Attendance, vehicle workshop and accommodation maintenance for one healthcare client.",
     ["Face or QR", "Geofence", "API", "Records"]),
    ("e-procurement", 32, "E-Procurement Platform", "Enterprise",
     "Purchase requests, bidding and multi-level approvals, synced with the ERP.",
     ["Request", "Bids", "Approvals", "Sage 300"]),
    ("lab-reports", 190, "DigiLab Lab Reports", "Healthcare",
     "Digitized the full lab report lifecycle for a clinical client.",
     ["Upload", "Review", "Approve", "Archive"]),
]


def card(slug, hue, title, domain, summary, flow):
    b = [f'<rect x="1" y="1" width="588" height="298" rx="18" fill="#ffffff" stroke="#dde3ec"/>',
         f'<path d="M1 19a18 18 0 0 1 18-18h552a18 18 0 0 1 18 18v87H1z" fill="{hsl(hue, .55, .93)}"/>']
    b.append(text(domain, 28, 38, 15, hsl(hue, .55, .30), "s"))
    widths = [width(s, "s", 13) + 22 for s in flow]
    gap = (534 - sum(widths)) / (len(flow) - 1)
    gap = min(gap, 34)
    x = 28
    for i, (s, w) in enumerate(zip(flow, widths)):
        if i:
            b.append(f'<path d="M{x - gap + 3:.1f} 73h{gap - 6:.1f}" stroke="{hsl(hue, .45, .55)}" stroke-width="2"/>')
        b.append(f'<rect x="{x:.1f}" y="58" width="{w:.1f}" height="30" rx="8" fill="#ffffff" stroke="{hsl(hue, .45, .75)}"/>')
        b.append(text(s, x + w / 2, 78, 13, INK, "s", "middle"))
        x += w + gap
    b.append(text(title, 28, 152, 27, INK, "serif"))
    for i, line in enumerate(wrap(summary, "r", 17, 530)):
        b.append(text(line, 28, 188 + i * 26, 17, BODY))
    b.append(text("Read the case study", 28, 272, 16, "#9a520c", "s"))
    svg(f"card-{slug}.svg", 590, 300, "".join(b), f"{title}. {summary}")


def stack():
    groups = [
        ("AI engineering", ["LLM integrations", "Agentic workflows", "Claude Code plugins"]),
        ("Back end", ["TypeScript", "Node.js", "NestJS", "Express.js", "GraphQL", "Prisma", "TypeORM", "Kafka", "Async workflows", "Strapi"]),
        ("Front end and mobile", ["React", "Next.js", "React Native", "Redux", "React Query", "Tailwind CSS"]),
        ("Data", ["PostgreSQL", "MySQL", "MongoDB", "Redis", "Firebase", "Supabase"]),
        ("Cloud and DevOps", ["AWS Lambda", "SQS", "SNS", "EC2", "RDS", "S3", "CloudWatch", "Docker", "Terraform", "GitHub Actions", "Jenkins"]),
    ]
    b, y = [], 30
    for name, chips in groups:
        b.append(text(name, 30, y + 23, 17, CREAM, "s"))
        x = 250
        for c in chips:
            w = width(c, "r", 16) + 28
            if x + w > 1172:
                x, y = 250, y + 46
            b.append(f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="36" rx="18" fill="{NAVY2}" stroke="{LINE}"/>')
            b.append(text(c, x + w / 2, y + 23, 16, CREAM, "r", "middle"))
            x += w + 10
        y += 58
    h = y + 8
    svg("stack.svg", 1200, h, f'<rect width="1200" height="{h}" rx="20" fill="{NAVY}"/>' + "".join(b),
        "Stack. " + ". ".join(f"{n}: {', '.join(c)}" for n, c in groups))


SITE = "https://raheel-butt.vercel.app"
MEDIUM = "https://medium.com/@buttraheel6"


def readme():
    buttons = [("portfolio", "View portfolio", SITE + "/", True),
               ("cv", "Download CV", SITE + "/Raheel-Butt-CV.pdf", False),
               ("linkedin", "LinkedIn", "https://www.linkedin.com/in/raheel-butt-fullstack-ai-engineer", False),
               ("medium", "Medium", MEDIUM, False)]
    for name, label, _, primary in buttons:
        button(name, label, primary)
    img = lambda src, alt, w: f'<img src="assets/{src}" alt="{alt}" width="{w}">'
    md = [f'<a href="{SITE}/">{img("hero.svg", "Raheel Butt, Associate Architect at Pikes Soft. I turn AI agents into a delivery pipeline you can trust. Open to remote roles.", "100%")}</a>',
          "",
          '<p align="center">\n' + "\n".join(f'  <a href="{u}"><img src="assets/btn-{n}.svg" alt="{l}" height="42"></a>' for n, l, u, _ in buttons) + "\n</p>",
          "",
          img("metrics.svg", "7+ years building software, 99.9% uptime on payment flows, about 70% shorter release cycles, $100K+ processed by a platform I led", "100%"),
          "", "## Selected work", "", '<p align="center">']
    for slug, _, title, _, summary, _ in PROJECTS:
        md.append(f'  <a href="{SITE}/work/{slug}">{img(f"card-{slug}.svg", title + ". " + summary, "49%")}</a>')
    md += ["</p>", "",
           "The AWS CI/CD skill is public: [code on GitHub](https://github.com/raheelsoft/agent-skills), "
           "[@raheelsoft/agent-skills on npm](https://www.npmjs.com/package/@raheelsoft/agent-skills).",
           "", "## Stack", "",
           img("stack.svg", "TypeScript, Node.js, NestJS, React, Next.js, React Native, PostgreSQL, MongoDB, Redis, AWS, Terraform, GitHub Actions, LLM integrations", "100%"),
           "", "## Writing", ""]
    md += [f"- [{t}]({MEDIUM}/{s})" for t, s in [
        ("Syncing GitHub Repositories Across Accounts Automatically", "syncing-github-repositories-across-accounts-automatically-the-right-way-c3c7ddba686b"),
        ("Stop Polling Your APIs: Use Server-Sent Events Instead", "stop-polling-your-apis-use-server-sent-events-sse-instead-91d9d3a0bdab"),
        ("Strengthen Your API Security with HMAC Signatures in NestJS", "strengthen-your-api-security-with-hmac-signatures-in-nestjs-52217ef9368c"),
        ("Integrating Kafka with Node.js", "integrating-kafka-with-node-js-building-real-time-applications-ac875d51bf95")]]
    md += ["", "## Certification", "",
           "[Claude Certified Architect – Foundations](https://www.credly.com/badges/bebf08f4-495d-4f74-9406-bdeb68fb9a3b/linked_in_profile), September 2026", ""]
    (OUT / "README.md").write_text("\n".join(md))


hero()
metrics()
for p in PROJECTS:
    card(*p)
stack()
readme()
