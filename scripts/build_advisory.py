"""
Builds the "Advisory Solutions" section of fcfc.ch.

    advisory-solutions/index.html                              overview page
    advisory-solutions/<slug>/index.html                       one detail page per product

All copy lives in PRODUCTS below; the pages share the same components (top bar, product
card, consultation form, engagement process, footer), so a wording change is made once here
and every page picks it up. Run after editing, then commit the generated pages:

    python scripts/build_advisory.py

Pricing
-------
Indicative budgets are published (decision Dec 2026) via STARTING_PRICES below. To hide them
again, set SHOW_STARTING_PRICES = False and rebuild; pages then show "Pricing upon request".

Consultation form
-----------------
The site has no server. While FORM_ENDPOINT is empty, the form validates the request and opens
the visitor's email app with the request pre-filled, addressed to info@fcfc.ch; nothing is sent
until the visitor presses Send. To submit directly, set FORM_ENDPOINT to an approved form
backend URL that accepts a POST and returns HTTP 2xx on success, then rebuild.
"""

import html
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "advisory-solutions")
SITE = "https://www.fcfc.ch"
CSS_V = "20261203c"
JS_V = "20261203a"

SHOW_STARTING_PRICES = True
STARTING_PRICES = {           # slug -> public indicative budget, shown when SHOW_STARTING_PRICES is True
    "ctrm-health-check": "CHF 5,000–12,000",
    "trading-operations-diagnostic": "CHF 8,000–20,000",
    "emir-remit-readiness": "CHF 5,000–15,000",
    "trading-desk-launch": "CHF 20,000–60,000+, depending on complexity",
    "fractional-coo": "CHF 4,000–12,000 per month",
}
FORM_ENDPOINT = ""            # empty = email hand-off (no server available)
CONTACT_EMAIL = "info@fcfc.ch"

# ---------------------------------------------------------------------------
# Line icons (24×24, stroke = currentColor)
# ---------------------------------------------------------------------------
ICONS = {
    "pulse": '<rect x="2.5" y="4" width="19" height="13" rx="1.5"/><path d="M8 21h8M12 17v4"/><path d="M5.5 11h3l1.5-3 3 6 1.5-3h4"/>',
    "flow": '<circle cx="5" cy="6" r="2.2"/><circle cx="19" cy="6" r="2.2"/><circle cx="12" cy="18" r="2.2"/><path d="M7.2 6h9.6M6.2 7.9l4.6 8.2M17.8 7.9l-4.6 8.2"/>',
    "shield": '<path d="M12 2.8l7.5 3v5.6c0 4.6-3.1 8.4-7.5 9.8-4.4-1.4-7.5-5.2-7.5-9.8V5.8z"/><path d="M8.6 12l2.4 2.4 4.6-4.8"/>',
    "launch": '<path d="M4 21V4"/><path d="M4 4.5h12.5l-2.2 3.8 2.2 3.8H4"/><path d="M2.5 21h9"/>',
    "ops": '<path d="M12 3l9 4.5-9 4.5-9-4.5z"/><path d="M3 12l9 4.5 9-4.5"/><path d="M3 16.5L12 21l9-4.5"/>',
    "compass": '<circle cx="12" cy="12" r="9"/><path d="M15.6 8.4l-2.1 5.1-5.1 2.1 2.1-5.1z"/>',
    "independent": '<path d="M12 3v18M5 7h14"/><path d="M5 7l-2.5 6a2.6 2.6 0 005 0zM19 7l-2.5 6a2.6 2.6 0 005 0z"/><path d="M8 21h8"/>',
    "expertise": '<path d="M3 20h18"/><path d="M5 20V10M10 20V6M15 20v-8M20 20V4"/>',
    "tech": '<rect x="7" y="7" width="10" height="10" rx="1"/><path d="M10 2.5v4.5M14 2.5v4.5M10 17v4.5M14 17v4.5M2.5 10H7M2.5 14H7M17 10h4.5M17 14h4.5"/>',
    "practical": '<path d="M14.5 6.5a4 4 0 00-5.3 5.3L3.5 17.5a1.8 1.8 0 002.6 2.6l5.7-5.7a4 4 0 005.3-5.3l-2.4 2.4-2.3-.4-.4-2.3z"/>',
    "lock": '<rect x="4.5" y="10.5" width="15" height="10.5" rx="1.5"/><path d="M8 10.5V7.5a4 4 0 018 0v3"/><path d="M12 14.5v3"/>',
    "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.6 2.5 3.9 5.5 3.9 9s-1.3 6.5-3.9 9c-2.6-2.5-3.9-5.5-3.9-9S9.4 5.5 12 3z"/>',
}


def icon(name, cls="ai-icon"):
    return (f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">{ICONS[name]}</svg>')


# ---------------------------------------------------------------------------
# Content
# ---------------------------------------------------------------------------
PRODUCTS = [
    {
        "slug": "ctrm-health-check",
        "num": "01",
        "name": "CTRM Health Check",
        "icon": "pulse",
        "kind": "project",
        "headline": "Is your CTRM system supporting your business — or holding it back?",
        "short": "An independent assessment of your CTRM or ETRM environment: where it supports the business, and where it holds it back.",
        "value": "An independent assessment of your existing CTRM or ETRM environment, identifying operational inefficiencies, technology limitations and opportunities for improvement.",
        "audience": ["Commodity trading companies", "Energy trading companies", "COO", "CIO / CTO", "Head of Trading", "Head of Operations"],
        "challenges": ["Excessive reliance on Excel", "Manual workarounds", "Duplicate data entry", "Inconsistent reporting",
                       "Limited position visibility", "Poor system integration", "Increasing maintenance costs", "Unsuccessful CTRM implementation"],
        "scope": ["Review of existing CTRM architecture", "Assessment of trade capture workflows", "Review of system functionality and business alignment",
                  "Analysis of interfaces and integrations", "Identification of manual processes", "Assessment of reporting and data quality",
                  "Review of operational controls", "Identification of scalability limitations"],
        "deliverables": ["Executive assessment report", "CTRM maturity assessment", "Prioritised findings and recommendations",
                         "Technology and process improvement roadmap", "Management presentation", "Recommended next steps"],
        "benefits": ["Improved operational visibility", "Reduced manual intervention", "Better system utilisation",
                     "Improved decision-making", "Clear technology investment priorities"],
        "outcomes": ["Clear technology investment priorities", "Reduced manual intervention", "Improved operational visibility"],
        "duration": "5–10 business days",
        "model": "Fixed-scope engagement",
        "cta": "Request a CTRM Health Check",
        "meta": "Independent CTRM / ETRM health check for commodity and energy trading companies: architecture, trade capture, integrations, data quality and a prioritised improvement roadmap. FC Finance Consulting, Zug.",
    },
    {
        "slug": "trading-operations-diagnostic",
        "num": "02",
        "name": "Trading Operations Diagnostic",
        "icon": "flow",
        "kind": "project",
        "headline": "Build more efficient, scalable and controlled trading operations.",
        "short": "A structured review of the front-to-back trade lifecycle to find bottlenecks, control gaps and room to automate.",
        "value": "A structured assessment of the entire commodity trade lifecycle, identifying operational bottlenecks, control weaknesses and opportunities for process optimisation.",
        "audience": ["Independent trading houses", "Growing commodity businesses", "COO", "CFO", "Head of Operations", "Head of Middle Office", "Head of Back Office"],
        "challenges": ["Fragmented operational processes", "Unclear responsibilities", "Manual reconciliations", "Settlement delays",
                       "Inconsistent trade documentation", "Limited operational transparency", "Difficulties scaling trading volumes"],
        "scope": ["Front-to-back trade lifecycle review", "Deal capture and confirmation", "Contract management", "Scheduling and logistics",
                  "Position and exposure reporting", "Invoicing and settlement", "Operational risk and controls",
                  "Organisational responsibilities", "Process automation opportunities"],
        "deliverables": ["Current-state process assessment", "Trade lifecycle process maps", "Operational gap analysis", "Risk and control assessment",
                         "Target operating model recommendations", "Prioritised improvement roadmap", "Executive presentation"],
        "benefits": ["Reduced operational complexity", "Improved process transparency", "Stronger operational controls",
                     "Better scalability", "Reduced dependency on manual processes"],
        "outcomes": ["Stronger operational controls", "Improved process transparency", "Better scalability"],
        "duration": "2–3 weeks",
        "model": "Fixed-scope engagement",
        "cta": "Request an Operations Diagnostic",
        "meta": "Front-to-back trading operations diagnostic for commodity businesses: deal capture, contracts, logistics, settlement, controls and a target operating model. FC Finance Consulting, Zug.",
    },
    {
        "slug": "emir-remit-readiness",
        "num": "03",
        "name": "EMIR & REMIT Readiness Review",
        "icon": "shield",
        "kind": "project",
        "headline": "Strengthen your regulatory reporting framework.",
        "short": "An independent review of your regulatory reporting workflows, data quality and controls.",
        "value": "An independent review of regulatory reporting processes, data quality and operational controls relevant to EMIR and REMIT obligations.",
        "audience": ["Energy trading companies", "Commodity derivatives traders", "Compliance departments", "CFO", "Head of Compliance", "Head of Regulatory Reporting"],
        "challenges": ["Complex reporting requirements", "Inconsistent reporting data", "Unclear reporting responsibilities",
                       "Manual regulatory workflows", "Reporting reconciliation issues", "Changing regulatory requirements"],
        "scope": ["Preliminary applicability assessment", "Review of regulatory reporting workflows", "Assessment of reporting responsibilities",
                  "Review of data completeness and quality", "Review of reconciliation procedures", "Assessment of reporting interfaces",
                  "Review of internal controls", "Identification of potential reporting gaps"],
        "deliverables": ["Regulatory readiness assessment", "Reporting process gap analysis", "Data quality findings",
                         "Control improvement recommendations", "Prioritised remediation roadmap", "Management summary"],
        "benefits": ["Improved reporting transparency", "Stronger operational controls", "Reduced reporting-related operational risks",
                     "Better preparation for regulatory changes"],
        "outcomes": ["Improved reporting transparency", "Stronger operational controls", "Better preparation for regulatory changes"],
        "duration": "1–2 weeks",
        "model": "Fixed-scope engagement",
        "cta": "Request a Regulatory Readiness Review",
        "disclaimer": "This service provides operational, technical and regulatory process advisory. It does not constitute legal advice or guarantee regulatory compliance. Applicable obligations must be assessed individually.",
        "meta": "EMIR and REMIT readiness review: regulatory reporting workflows, data quality, reconciliations and controls, with a prioritised remediation roadmap. Process advisory, not legal advice. FC Finance Consulting, Zug.",
    },
    {
        "slug": "trading-desk-launch",
        "num": "04",
        "name": "Trading Desk Launch",
        "icon": "launch",
        "kind": "project",
        "headline": "Build your commodity trading business on the right foundations.",
        "short": "Advisory support for setting up a new trading operation, launching a desk or entering a new market on sound foundations.",
        "value": "End-to-end advisory support for establishing new commodity trading operations, launching trading desks or entering new markets.",
        "audience": ["Commodity trading startups", "Investors", "Established businesses entering commodity markets", "Producers developing trading capabilities",
                     "Companies expanding into new jurisdictions", "CEO", "Founder", "Managing Director"],
        "challenges": ["Lack of trading infrastructure", "Unclear operating model", "Technology selection", "Limited operational expertise",
                       "Market entry complexity", "Trade finance requirements", "Regulatory and organisational readiness"],
        "scope": ["Business and operating model design", "Trading process architecture", "CTRM / ETRM requirements", "Technology selection support",
                  "Trade finance infrastructure advisory", "Operational organisation", "Risk and control framework",
                  "Regulatory readiness coordination", "Logistics and settlement process design", "Implementation planning"],
        "deliverables": ["Trading desk implementation blueprint", "Target operating model", "Technology requirements specification",
                         "Operational process framework", "Implementation roadmap", "Resource and dependency assessment", "Project governance recommendations"],
        "benefits": ["Faster and more structured market entry", "Reduced implementation risks", "Scalable operational infrastructure",
                     "Better alignment between trading and technology", "Clear implementation priorities"],
        "outcomes": ["Faster and more structured market entry", "Reduced implementation risks", "Scalable operational infrastructure"],
        "duration": "4–12 weeks, depending on scope",
        "model": "Tailored project proposal",
        "cta": "Discuss Your Trading Desk Launch",
        "meta": "Advisory for launching a commodity trading desk or entering a new market: operating model, CTRM requirements, trade finance infrastructure, controls and implementation roadmap. FC Finance Consulting, Zug.",
    },
    {
        "slug": "fractional-coo",
        "num": "05",
        "name": "Fractional COO & Strategic Trading Advisory",
        "form_name": "Fractional COO & Strategic Advisory",
        "icon": "compass",
        "kind": "ongoing",
        "headline": "Senior commodity trading expertise — without the need for a full-time executive.",
        "short": "Ongoing access to senior trading, operations and technology expertise, without a full-time executive hire.",
        "value": "Flexible, ongoing access to senior commodity trading, operational and technology expertise for businesses requiring strategic and hands-on support.",
        "audience": ["Small and medium-sized trading houses", "Growing commodity businesses", "Commodity trading startups",
                     "Founders and management teams", "Companies undergoing operational transformation"],
        "challenges": ["Limited senior operational resources", "Rapid business growth", "Technology transformation", "Operational complexity",
                       "Lack of internal CTRM expertise", "Need for independent strategic advice"],
        "scope": ["Ongoing management advisory", "Trading operations optimisation", "Technology strategy", "CTRM project oversight",
                  "Vendor coordination", "Operational risk management support", "Business development advisory",
                  "Management decision support", "Transformation programme coordination"],
        "deliverables_note": "Depending on the agreed engagement:",
        "deliverables": ["Regular management advisory sessions", "Monthly operational review", "Strategic recommendations", "Project oversight",
                         "Management reporting", "Prioritised action plans", "Ongoing implementation support"],
        "benefits": ["Access to senior expertise", "Flexible engagement structure", "Reduced fixed management costs",
                     "Continuity of advisory support", "Improved execution of strategic initiatives"],
        "outcomes": ["Access to senior expertise", "Flexible engagement structure", "Continuity of advisory support"],
        "duration": None,
        "engagement": "Monthly retainer with individually agreed scope, availability and responsibilities.",
        "model": "Monthly advisory retainer",
        "cta": "Discuss an Advisory Partnership",
        "meta": "Fractional COO and strategic advisory for commodity trading businesses: ongoing senior support on trading operations, CTRM oversight, technology strategy and transformation. FC Finance Consulting, Zug.",
    },
    {
        "slug": "outsourced-trading-operations",
        "num": "06",
        "name": "Outsourced Commodity Trading Operations",
        "icon": "ops",
        "kind": "ongoing",
        "kind_label": "Ongoing service",
        "headline": "You focus on trading. We take care of the operations.",
        "short": "End-to-end operational support for small and growing trading companies, from trade capture to settlement and reconciliation.",
        "value": "Flexible, end-to-end operational support for small and growing commodity trading companies, covering the full deal lifecycle — from trade capture and contract execution to logistics, settlement and reconciliation.",
        "audience": ["Small and medium-sized trading houses", "Commodity trading startups", "Growing companies without a dedicated back office",
                     "Trading teams opening a new book or commodity", "Founders", "CFO"],
        "challenges": ["No dedicated operations team", "Traders spending time on contracts, documents and invoices", "Key-person dependency in operations",
                       "Delays in documentation, invoicing and payments", "Errors and gaps in reconciliations", "High cost of building an in-house back office too early"],
        "scope": ["Trade capture and deal maintenance", "Contract execution and trade confirmations", "Logistics and shipment coordination",
                  "Shipping and trade documentation", "Letters of credit and documentary collections", "Invoicing and payments",
                  "Settlement and reconciliation", "Operational reporting"],
        "deliverables_note": "Depending on the agreed service:",
        "deliverables": ["Agreed operating procedures and service levels", "Trade and contract records maintained in your systems",
                         "Shipment and documentation tracking", "Invoices and settlement statements", "Reconciliation reports",
                         "Regular operational reporting to management"],
        "benefits": ["Traders free to focus on trading", "Operations that scale with your volumes", "Lower fixed costs than an in-house back office",
                     "Fewer errors and delays in documentation and settlement", "Continuity that does not depend on individual employees"],
        "outcomes": ["Traders free to focus on trading", "Lower fixed costs than an in-house back office", "Operations that scale with your volumes"],
        "duration": None,
        "engagement": "Ongoing service with agreed scope, volumes and service levels. Can start with a single commodity or a defined set of trades.",
        "model": "Monthly service agreement",
        "cta": "Discuss Outsourced Operations",
        "meta": "Outsourced commodity trading operations for small and growing trading companies: trade capture, contracts, logistics, documentation, invoicing, settlement and reconciliation. FC Finance Consulting, Zug.",
    },
]

PRICING_NOTE = ("Budgets are indicative ranges excluding VAT and expenses. Every engagement is scoped with you first; "
                "the final fee is set out in a written proposal once we understand your requirements.")
PRICING_NOTE_HIDDEN = ("Every engagement is scoped with you first. Fixed-scope engagements, tailored project proposals and "
                       "monthly advisory retainers are priced upon request, once we understand your requirements.")

FORM_OPTIONS = [p.get("form_name", p["name"]) for p in PRODUCTS] + ["Other / Not sure yet"]

PROCESS = [
    ("Discover", "Understand your business, challenges and objectives."),
    ("Assess", "Define the scope and evaluate the current situation."),
    ("Recommend", "Deliver practical, prioritised recommendations."),
    ("Execute", "Support implementation where required."),
]

WHY = [
    ("independent", "Independent advisory", "Vendor-neutral advice on systems, processes and partners, focused on what fits your business."),
    ("expertise", "Deep commodity trading expertise", "More than 20 years across physical and financial commodity trading operations."),
    ("tech", "Technology and operational experience", "Two commodity trading and risk management systems designed and implemented from the ground up."),
    ("practical", "Practical implementation focus", "Recommendations sized to what your team can actually implement, prioritised by business impact."),
    ("lock", "Confidential client engagements", "Every engagement is handled with discretion and professional integrity."),
    ("globe", "Switzerland-based, international perspective", "Based in Zug, working with trading businesses, refiners and banks across Europe, Africa, the Gulf and Asia."),
]

e = html.escape


def has_price(p):
    return bool(SHOW_STARTING_PRICES and STARTING_PRICES.get(p["slug"]))


def price_line(p):
    if SHOW_STARTING_PRICES and STARTING_PRICES.get(p["slug"]):
        return e(STARTING_PRICES[p["slug"]])
    return "Pricing upon request"


# ---------------------------------------------------------------------------
# Shared components
# ---------------------------------------------------------------------------
def head(title, desc, path, jsonld):
    url = SITE + path
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="FC Finance Consulting GmbH">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/assets/logo.png">
<meta name="twitter:card" content="summary">
<meta name="fcfc-base" content="/">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wght@600;700;800&family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/style.css?v={CSS_V}">
<link rel="icon" href="/assets/favicon/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="/assets/favicon/favicon-32x32.png">
<link rel="icon" type="image/png" sizes="16x16" href="/assets/favicon/favicon-16x16.png">
<link rel="apple-touch-icon" sizes="180x180" href="/assets/favicon/apple-touch-icon.png">
<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>
</head>
<body class="ai-page">
<!-- Generated by scripts/build_advisory.py — edit the script, not this file. -->
"""


def topbar():
    return f"""
<nav class="topbar" aria-label="Main">
  <div class="wrap topbar-inner">
    <a class="topbar-brand" href="/" aria-label="FC Finance Consulting GmbH — home">
      <img class="topbar-logo" src="/assets/logo-mark.png" alt="FCFC" width="480" height="137">
      <span class="topbar-name">FC Finance Consulting <span>GmbH</span></span>
    </a>
    <div class="topbar-links">
      <a href="/#services">Advisory</a>
      <a href="/advisory-solutions/" aria-current="page">Advisory solutions</a>
      <a href="/#footprint">Regions</a>
      <a href="/#banks">Trade finance</a>
      <a href="/#news">Desk notes</a>
    </div>
  </div>
</nav>
"""


def footer():
    return f"""
<footer class="contact" id="contact">
  <div class="wrap">
    <div class="contact-grid">
      <div>
        <span class="wordmark small">FC Finance Consulting</span>
        <span class="wordmark-suffix small">GmbH</span>
      </div>
      <div class="contact-links">
        <a href="/advisory-solutions/">Advisory solutions</a>
        <a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a>
        <a href="https://www.linkedin.com/company/fcfcgmbh" target="_blank" rel="noopener">LinkedIn</a>
        <span>Zugerstrasse 20, 6314 Unterägeri</span>
      </div>
    </div>
    <div class="copyright">&copy; 2026 FC Finance Consulting GmbH. All rights reserved.</div>
  </div>
</footer>

<script src="/assets/advisory.js?v={JS_V}" defer></script>
</body>
</html>
"""


def kind_label(p):
    if p.get("kind_label"):
        return p["kind_label"]
    return "Ongoing advisory" if p["kind"] == "ongoing" else "Project-based"


def term_line(p):
    return p["duration"] if p["duration"] else p["model"]


def card(p, heading="h3"):
    outs = "".join(f"<li>{e(o)}</li>" for o in p["outcomes"])
    term_label = "Indicative duration" if p["duration"] else "Engagement model"
    budget = f'<div><dt>Indicative budget</dt><dd>{e(price_line(p))}</dd></div>' if has_price(p) else ""
    return f"""
        <article class="ai-card{' ai-card-ongoing' if p['kind'] == 'ongoing' else ''}">
          <div class="ai-card-top">
            {icon(p['icon'])}
            <span class="ai-kind">{kind_label(p)}</span>
          </div>
          <{heading} class="ai-card-title"><a href="/advisory-solutions/{p['slug']}/">{e(p['name'])}</a></{heading}>
          <p class="ai-card-value">{e(p['short'])}</p>
          <ul class="ai-outcomes" aria-label="Key outcomes">{outs}</ul>
          <dl class="ai-card-term"><div><dt>{term_label}</dt><dd>{e(term_line(p))}</dd></div>{budget}</dl>
          <div class="ai-card-actions">
            <a class="link-cta" href="/advisory-solutions/{p['slug']}/#request">{e(p['cta'])}<span aria-hidden="true">&rarr;</span></a>
            <a class="ai-more" href="/advisory-solutions/{p['slug']}/">Learn more<span class="sr-only"> about {e(p['name'])}</span></a>
          </div>
        </article>"""


def process_block():
    steps = "".join(
        f'<li class="ai-step"><span class="ai-step-num">0{i}</span><h3>{e(t)}</h3><p>{e(d)}</p></li>'
        for i, (t, d) in enumerate(PROCESS, 1)
    )
    return f"""
  <section class="ai-section ai-process" aria-labelledby="process-title">
    <div class="wrap">
      <div class="section-label">How we work</div>
      <h2 class="ai-h2" id="process-title">A clear engagement process</h2>
      <ol class="ai-steps">{steps}</ol>
    </div>
  </section>
"""


def form_block(selected, heading, intro, form_id="request"):
    opts = ['<option value="" disabled' + ("" if selected else " selected") + '>Select a solution</option>']
    for o in FORM_OPTIONS:
        sel = " selected" if o == selected else ""
        opts.append(f'<option value="{e(o)}"{sel}>{e(o)}</option>')
    opts = "\n              ".join(opts)
    endpoint = e(FORM_ENDPOINT)
    mode_note = ("" if FORM_ENDPOINT else
                 f'<p class="ai-form-mode">Sending opens your email application with this request pre-filled and addressed to {CONTACT_EMAIL}. Nothing is sent until you press Send there.</p>')
    return f"""
  <section class="ai-section ai-request" id="{form_id}" aria-labelledby="{form_id}-title">
    <div class="wrap ai-request-grid">
      <div class="ai-request-copy">
        <div class="section-label light">Consultation request</div>
        <h2 class="ai-h2 light" id="{form_id}-title">{e(heading)}</h2>
        <p>{e(intro)}</p>
        <p class="ai-request-note">Please do not include confidential trading information or attach business documents at this stage. We will agree a confidential channel once an engagement is being discussed.</p>
        <p class="ai-request-alt">Prefer email? Write to <a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a>.</p>
      </div>
      <form class="ai-form" novalidate data-endpoint="{endpoint}" data-mailto="{CONTACT_EMAIL}">
        <div class="ai-hp" aria-hidden="true">
          <label for="{form_id}-website">Leave this field empty</label>
          <input id="{form_id}-website" name="website" type="text" tabindex="-1" autocomplete="off">
        </div>
        <div class="ai-field ai-field-full">
          <label for="{form_id}-solution">Advisory solution <span class="ai-req" aria-hidden="true">*</span></label>
          <select id="{form_id}-solution" name="solution" required>
              {opts}
          </select>
        </div>
        <div class="ai-field">
          <label for="{form_id}-name">Full name <span class="ai-req" aria-hidden="true">*</span></label>
          <input id="{form_id}-name" name="name" type="text" autocomplete="name" required maxlength="120">
        </div>
        <div class="ai-field">
          <label for="{form_id}-company">Company name <span class="ai-req" aria-hidden="true">*</span></label>
          <input id="{form_id}-company" name="company" type="text" autocomplete="organization" required maxlength="160">
        </div>
        <div class="ai-field">
          <label for="{form_id}-email">Business email <span class="ai-req" aria-hidden="true">*</span></label>
          <input id="{form_id}-email" name="email" type="email" autocomplete="email" required maxlength="160">
        </div>
        <div class="ai-field">
          <label for="{form_id}-title">Job title</label>
          <input id="{form_id}-title" name="job_title" type="text" autocomplete="organization-title" maxlength="120">
        </div>
        <div class="ai-field">
          <label for="{form_id}-country">Country</label>
          <input id="{form_id}-country" name="country" type="text" autocomplete="country-name" maxlength="80">
        </div>
        <div class="ai-field">
          <label for="{form_id}-phone">Phone number</label>
          <input id="{form_id}-phone" name="phone" type="tel" autocomplete="tel" maxlength="40">
        </div>
        <div class="ai-field ai-field-full">
          <label for="{form_id}-timeframe">Preferred engagement timeframe</label>
          <select id="{form_id}-timeframe" name="timeframe">
              <option value="">No preference</option>
              <option>Within the next month</option>
              <option>In 1–3 months</option>
              <option>In 3–6 months</option>
              <option>Exploring options</option>
          </select>
        </div>
        <div class="ai-field ai-field-full">
          <label for="{form_id}-desc">Project description</label>
          <textarea id="{form_id}-desc" name="description" rows="5" maxlength="1200" aria-describedby="{form_id}-desc-hint"></textarea>
          <span class="ai-hint" id="{form_id}-desc-hint">A short outline of your situation and objectives is enough. No confidential data, please.</span>
        </div>
        <div class="ai-field ai-field-full ai-consent">
          <input id="{form_id}-consent" name="consent" type="checkbox" required>
          <label for="{form_id}-consent">I agree that FC Finance Consulting GmbH uses the details above to respond to my enquiry. <span class="ai-req" aria-hidden="true">*</span></label>
        </div>
        <p class="ai-privacy">Privacy notice: we use the information you provide only to respond to your enquiry and to prepare a possible proposal. It is not sold, not shared with third parties for their own purposes and not added to marketing lists. To have it deleted, write to <a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a>.</p>
        {mode_note}
        <div class="ai-form-actions">
          <button class="btn ai-submit" type="submit">Send consultation request</button>
          <span class="ai-req-note"><span aria-hidden="true">*</span> Required</span>
        </div>
        <div class="ai-status" role="status" aria-live="polite" tabindex="-1" hidden></div>
      </form>
    </div>
  </section>
"""


def list_block(title, items, cls=""):
    lis = "".join(f"<li>{e(i)}</li>" for i in items)
    return f'<div class="ai-block {cls}"><h2 class="ai-h3">{e(title)}</h2><ul class="ai-list">{lis}</ul></div>'


def org_ld():
    return {
        "@type": "Organization",
        "name": "FC Finance Consulting GmbH",
        "url": SITE + "/",
        "email": CONTACT_EMAIL,
        "address": {"@type": "PostalAddress", "streetAddress": "Zugerstrasse 20", "postalCode": "6314",
                    "addressLocality": "Unterägeri", "addressRegion": "Zug", "addressCountry": "CH"},
    }


# ---------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------
def overview():
    project = [p for p in PRODUCTS if p["kind"] == "project"]
    ongoing = [p for p in PRODUCTS if p["kind"] == "ongoing"]
    why = "".join(f'<li class="ai-why-item">{icon(ic)}<h3>{e(t)}</h3><p>{e(d)}</p></li>' for ic, t, d in WHY)
    ld = {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": "Advisory solutions — FC Finance Consulting GmbH",
        "itemListElement": [
            {"@type": "ListItem", "position": i, "url": f"{SITE}/advisory-solutions/{p['slug']}/", "name": p["name"]}
            for i, p in enumerate(PRODUCTS, 1)
        ],
    }
    out = head("Advisory Solutions for Commodity Trading Businesses — FC Finance Consulting GmbH",
               "Consulting and operational services for commodity trading businesses: CTRM Health Check, Trading Operations Diagnostic, EMIR & REMIT Readiness Review, Trading Desk Launch, Fractional COO advisory and outsourced trading operations. Independent, Zug-based.",
               "/advisory-solutions/", ld)
    out += topbar()
    out += f"""
<header class="hero ai-hero">
  <div class="wrap">
    <nav class="ai-crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span aria-hidden="true">/</span><span aria-current="page">Advisory solutions</span></nav>
    <div class="eyebrow"><span class="eyebrow-flag" aria-hidden="true"></span>Independent expertise · Defined scope · Practical outcomes</div>
    <h1 class="hero-headline ai-hero-title">Specialised advisory solutions for commodity trading businesses</h1>
    <p class="hero-lede">From independent CTRM assessments to operational transformation and strategic advisory — practical expertise tailored to your business.</p>
    <p class="ai-hero-sub">Specialised consulting engagements designed to help commodity trading businesses improve their technology, operations, regulatory readiness and growth capabilities.</p>
    <div class="hero-actions">
      <a class="link-cta" href="#consultation">Book an introductory consultation<span aria-hidden="true">&rarr;</span></a>
      <a class="link-cta link-cta-quiet" href="#solutions">Explore our solutions<span aria-hidden="true">&darr;</span></a>
    </div>
  </div>
</header>

<main>
  <section class="ai-section" id="solutions" aria-labelledby="solutions-title">
    <div class="wrap">
      <div class="section-label">Project-based engagements</div>
      <h2 class="ai-h2" id="solutions-title">Defined scope, clear deliverables</h2>
      <div class="ai-cards">{''.join(card(p) for p in project)}
      </div>
      <div class="section-label ai-label-gap">Ongoing advisory &amp; services</div>
      <div class="ai-cards ai-cards-ongoing">{''.join(card(p) for p in ongoing)}
      </div>
      <p class="ai-pricing-note">{PRICING_NOTE if SHOW_STARTING_PRICES else PRICING_NOTE_HIDDEN}</p>
    </div>
  </section>
{process_block()}
  <section class="ai-section ai-why" aria-labelledby="why-title">
    <div class="wrap">
      <div class="section-label">Why FCFC</div>
      <h2 class="ai-h2" id="why-title">Independent advice from people who have run trading operations</h2>
      <ul class="ai-why-grid">{why}</ul>
    </div>
  </section>

  <section class="ai-section ai-final" aria-labelledby="final-title">
    <div class="wrap ai-final-inner">
      <h2 class="ai-h2" id="final-title">Let's discuss your trading business.</h2>
      <p>Every trading business is different. We tailor our advisory engagements to your operational needs, technology environment and strategic objectives.</p>
      <a class="btn" href="#consultation">Schedule an introductory consultation</a>
    </div>
  </section>
{form_block(None, "Schedule an introductory consultation", "Tell us briefly where you stand and which solution you are considering. If you are not sure yet, choose “Other / Not sure yet” — the first conversation is about understanding your situation.", "consultation")}
</main>
"""
    out += footer()
    return out


def detail(p):
    others = [o for o in PRODUCTS if o["slug"] != p["slug"]]
    term_rows = []
    if p["duration"]:
        term_rows.append(("Indicative duration", p["duration"]))
    if p.get("engagement"):
        term_rows.append(("Engagement model", p["engagement"]))
    term_rows.append(("Commercial model", p["model"]))
    term_rows.append(("Indicative budget" if has_price(p) else "Pricing", price_line(p)))
    budget_note = '<p class="ai-terms-note">Indicative range, excl. VAT and expenses. Final fee per written proposal.</p>' if has_price(p) else ""
    terms = "".join(f"<div><dt>{e(a)}</dt><dd>{e(b)}</dd></div>" for a, b in term_rows)
    deliv_note = f'<p class="ai-block-note">{e(p["deliverables_note"])}</p>' if p.get("deliverables_note") else ""
    deliv = "".join(f"<li>{e(i)}</li>" for i in p["deliverables"])
    disclaimer = (f'<aside class="ai-disclaimer" aria-label="Important notice"><strong>Important</strong><p>{e(p["disclaimer"])}</p></aside>'
                  if p.get("disclaimer") else "")
    path = f"/advisory-solutions/{p['slug']}/"
    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Service",
                "name": p["name"],
                "description": p["value"],
                "serviceType": "Commodity trading advisory",
                "url": SITE + path,
                "areaServed": "Worldwide",
                "provider": org_ld(),
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
                    {"@type": "ListItem", "position": 2, "name": "Advisory solutions", "item": SITE + "/advisory-solutions/"},
                    {"@type": "ListItem", "position": 3, "name": p["name"], "item": SITE + path},
                ],
            },
        ],
    }
    related = "".join(
        f'<li><a href="/advisory-solutions/{o["slug"]}/">{icon(o["icon"])}<span>{e(o["name"])}</span><span class="ai-rel-arrow" aria-hidden="true">&rarr;</span></a></li>'
        for o in others
    )
    out = head(f"{p['name']} — Advisory Solutions — FC Finance Consulting GmbH", p["meta"], path, ld)
    out += topbar()
    out += f"""
<header class="hero ai-hero ai-hero-detail">
  <div class="wrap ai-detail-grid">
    <div>
      <nav class="ai-crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span aria-hidden="true">/</span><a href="/advisory-solutions/">Advisory solutions</a><span aria-hidden="true">/</span><span aria-current="page">{e(p['name'])}</span></nav>
      <div class="ai-detail-kicker">{icon(p['icon'])}<span>{p['num']} · {kind_label(p)}</span></div>
      <h1 class="ai-detail-title">{e(p['name'])}</h1>
      <p class="ai-detail-headline">{e(p['headline'])}</p>
      <p class="hero-lede">{e(p['value'])}</p>
      <div class="hero-actions">
        <a class="link-cta" href="#request">{e(p['cta'])}<span aria-hidden="true">&rarr;</span></a>
      </div>
    </div>
    <aside class="ai-terms" aria-label="Engagement terms">
      <dl>{terms}</dl>
      {budget_note}<a class="btn" href="#request">{e(p['cta'])}</a>
    </aside>
  </div>
</header>

<main>
  <section class="ai-section ai-detail-body">
    <div class="wrap">
      <div class="ai-two">
        {list_block("Who it is for", p["audience"], "ai-block-tags")}
        {list_block("Typical challenges", p["challenges"])}
      </div>
      <div class="ai-two">
        {list_block("Scope of engagement", p["scope"])}
        <div class="ai-block"><h2 class="ai-h3">Key deliverables</h2>{deliv_note}<ul class="ai-list ai-list-check">{deliv}</ul></div>
      </div>
      <div class="ai-benefits">
        <h2 class="ai-h3">Expected business benefits</h2>
        <ul>{''.join(f"<li>{e(b)}</li>" for b in p["benefits"])}</ul>
      </div>
      {disclaimer}
    </div>
  </section>
{process_block()}
{form_block(p.get("form_name", p["name"]), p["cta"], "Share a few details about your business and what you would like to achieve. We will come back to you to arrange a first conversation and, where it makes sense, a scoped proposal.")}
  <section class="ai-section ai-related" aria-labelledby="related-title">
    <div class="wrap">
      <div class="section-label">Other advisory solutions</div>
      <h2 class="ai-h3" id="related-title">Explore related engagements</h2>
      <ul class="ai-related-list">{related}</ul>
      <p class="ai-back"><a class="link-cta link-cta-quiet" href="/advisory-solutions/">All advisory solutions<span aria-hidden="true">&rarr;</span></a></p>
    </div>
  </section>
</main>
"""
    out += footer()
    return out


def write(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print("written", os.path.relpath(path, ROOT))


def main():
    write(os.path.join(OUT, "index.html"), overview())
    for p in PRODUCTS:
        write(os.path.join(OUT, p["slug"], "index.html"), detail(p))


if __name__ == "__main__":
    main()
