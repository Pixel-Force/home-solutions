#!/usr/bin/env python3
"""Regenerate the entire static site from config/site.config.json + config/catalog.json.
Usage: python3 build.py   (stdlib only)
Customising for a new business = edit the two config files, replace photos in
assets/images/, then run this script. Generated HTML is overwritten."""
import json, html, os, shutil, urllib.parse, datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = json.load(open(os.path.join(ROOT, "config/site.config.json")))
CAT = json.load(open(os.path.join(ROOT, "config/catalog.json")))
CATEGORIES = CAT["categories"]; PRODUCTS = CAT["products"]; BRANDS = CAT["brands"]
SERVICES = CAT["services"]; FAQS = CAT["faqs"]; GALLERY = CAT["gallery"]
cat_by = {c["slug"]: c for c in CATEGORIES}
brand_by = {b["slug"]: b for b in BRANDS}
ROUTES = []

def e(s): return html.escape(str(s), quote=True)
def prefix(depth): return "../" * depth
def url(depth, route=""):
    # Explicit index.html so links work when opened as local files / in a
    # file preview, not only behind a web server that resolves folders.
    if route == "": return (prefix(depth) or "./") + "index.html"
    return prefix(depth) + route.rstrip("/") + "/index.html"
def img(depth, name): return prefix(depth) + "assets/images/" + name
def wa(msg): return "https://wa.me/%s?text=%s" % (SITE["whatsapp_number"], urllib.parse.quote(msg))
def canonical(route): return SITE["base_url"].rstrip("/") + "/" + route
def products_in(slug): return [p for p in PRODUCTS if p["category"] == slug]
def brand_products(slug): return [p for p in PRODUCTS if p["brand"] == slug]

NAV = [("Home", "", "home"), ("About Us", "about-us/", "about"), ("Products", "products/", "products"),
       ("Categories", "categories/", "categories"), ("Brands", "brands/", "brands"),
       ("Services", "services/", "services"), ("Contact", "contact-us/", "contact")]

def header(depth, active):
    p = prefix(depth)
    mega = "".join(
        f'<a href="{url(depth,"categories/"+c["slug"]+"/")}"><img src="{img(depth,c["image"])}" alt="{e(c["name"])}" loading="lazy">'
        f'<span>{e(c["name"])}<small>{len(products_in(c["slug"]))} products</small></span></a>' for c in CATEGORIES)
    brand_dd = "".join(f'<a href="{url(depth,"brands/"+b["slug"]+"/")}"><span><b>{e(b["name"])}</b><small>{len(brand_products(b["slug"]))} products</small></span></a>' for b in BRANDS)
    items = ""
    for label, route, key in NAV:
        cls = ' class="active"' if key == active else ""
        dd = ""
        if key == "products":
            dd = f'<div class="dropdown mega" role="menu">{mega}</div>'
        elif key == "brands":
            dd = f'<div class="dropdown" role="menu">{brand_dd}</div>'
        items += f'<li><a href="{url(depth,route)}"{cls}>{label}</a>{dd}</li>'
    mobile = "".join(f'<a href="{url(depth,r)}">{l}</a>' for l, r, _ in NAV)
    mobile += (f'<a href="{url(depth,"wholesale/")}">Wholesale</a><a href="{url(depth,"gallery/")}">Gallery</a>'
               f'<a href="{url(depth,"faq/")}">FAQ</a><a href="{url(depth,"request-a-quote/")}">Request a Quote</a>')
    return f"""
<div class="announce"><div class="wrap"><span>{e(SITE['announcement'])}</span>
<span class="hide-s"><a href="tel:{e(SITE['phone_tel'])}">☎ {e(SITE['phone_display'])}</a> &nbsp;·&nbsp;
<a href="{wa('Hello '+SITE['business_name']+', I have an enquiry.')}" target="_blank" rel="noopener">WhatsApp us</a></span></div></div>
<header class="site"><div class="wrap nav">
<a class="logo" href="{url(depth)}" aria-label="{e(SITE['business_name'])} home"><span class="logo-mark">{e(SITE['logo_text'][0])}</span>
<span><b>{e(SITE['logo_text'])}</b><small>{e(SITE['logo_suffix'])}</small></span></a>
<nav aria-label="Main navigation"><ul class="menu">{items}</ul></nav>
<div class="nav-actions">
<button class="icon-btn" data-open-search aria-label="Search products">⌕</button>
<a class="btn btn-wa" href="{wa('Hello '+SITE['business_name']+', I have an enquiry.')}" target="_blank" rel="noopener">WhatsApp</a>
<button class="icon-btn burger" id="burger" aria-label="Open menu">☰</button>
</div></div></header>
<div class="scrim" id="scrim"></div>
<nav class="mobile-nav" id="mobileNav" aria-hidden="true" aria-label="Mobile navigation">
<button class="icon-btn" id="mobileClose" aria-label="Close menu" style="float:right">✕</button>
<p class="eyebrow">Menu</p>{mobile}
<p style="margin-top:1.4rem"><a class="btn btn-wa" href="{wa('Hello '+SITE['business_name']+', I have an enquiry.')}" target="_blank" rel="noopener">Chat on WhatsApp</a></p></nav>
<div class="search-overlay" id="searchOverlay" role="dialog" aria-modal="true" aria-label="Search">
<div class="search-box"><label for="searchInput">Search products, categories and brands</label>
<input id="searchInput" type="search" placeholder="Try “geyser”, “hood”, “tiles”…" autocomplete="off">
<div class="search-results" id="searchResults"></div>
<p class="muted" style="font-size:.85rem;margin-top:1rem">Press Esc to close.</p></div></div>"""

def footer(depth):
    cats = "".join(f'<a href="{url(depth,"categories/"+c["slug"]+"/")}">{e(c["name"])}</a>' for c in CATEGORIES[:6])
    return f"""
<footer class="site"><div class="wrap"><div class="foot-grid">
<div><a class="logo" href="{url(depth)}" style="color:#fff"><span class="logo-mark">{e(SITE['logo_text'][0])}</span>
<span><b>{e(SITE['logo_text'])}</b><small style="color:#8fa3bf">{e(SITE['logo_suffix'])}</small></span></a>
<p style="margin-top:1.1rem">{e(SITE['description'])}</p>
<p><a href="{e(SITE['socials']['facebook'])}" target="_blank" rel="noopener" style="display:inline">Facebook</a> ·
<a href="{e(SITE['socials']['instagram'])}" target="_blank" rel="noopener" style="display:inline">Instagram</a> ·
<a href="{e(SITE['socials']['youtube'])}" target="_blank" rel="noopener" style="display:inline">YouTube</a></p></div>
<div><h4>Quick Links</h4>
<a href="{url(depth)}">Home</a><a href="{url(depth,'about-us/')}">About Us</a><a href="{url(depth,'products/')}">Products</a>
<a href="{url(depth,'services/')}">Services</a><a href="{url(depth,'wholesale/')}">Wholesale</a>
<a href="{url(depth,'gallery/')}">Gallery</a><a href="{url(depth,'faq/')}">FAQ</a><a href="{url(depth,'contact-us/')}">Contact</a></div>
<div><h4>Product Categories</h4>{cats}<a href="{url(depth,'brands/')}">All Brands</a></div>
<div><h4>Get in Touch</h4>
<a href="tel:{e(SITE['phone_tel'])}">☎ {e(SITE['phone_display'])}</a>
<a href="{wa('Hello '+SITE['business_name']+', I have an enquiry.')}" target="_blank" rel="noopener">WhatsApp: {e(SITE['phone_display'])}</a>
<a href="mailto:{e(SITE['email'])}">✉ {e(SITE['email'])}</a>
<p>📍 {e(SITE['address'])}<br>🕘 {e(SITE['hours'])}</p>
<a class="btn btn-gold" href="{url(depth,'request-a-quote/')}" style="margin-top:.6rem">Request a Quote</a></div>
</div>
<div class="foot-bottom"><span>© <span data-year></span> {e(SITE['business_name'])}. All rights reserved.</span>
<span><a href="{url(depth,'privacy-policy/')}">Privacy Policy</a> · <a href="{url(depth,'terms-and-conditions/')}">Terms &amp; Conditions</a></span></div>
</div></footer>
<a class="wa-float" href="{wa('Hello '+SITE['business_name']+', I have an enquiry.')}" target="_blank" rel="noopener" aria-label="Chat on WhatsApp">✆</a>
<div class="lightbox" id="lightbox" role="dialog" aria-modal="true" aria-label="Image viewer">
<button class="lb-close" id="lbClose" aria-label="Close image viewer">✕</button>
<figure style="margin:0"><img id="lbImg" src="" alt=""><figcaption id="lbCap"></figcaption></figure></div>"""

def layout(depth, route, title, desc, active, body, og_image=None, jsonld=None):
    p = prefix(depth); c = SITE["colors"]
    vars_css = (f"--primary:{c['primary']};--secondary:{c['secondary']};--bg:{c['background']};--surface:{c['surface']};"
                f"--text:{c['text']};--muted:{c['muted']};--accent:{c['accent']};--border:{c['border']}")
    org = {"@context": "https://schema.org", "@type": "LocalBusiness", "name": SITE["business_name"],
           "description": SITE["description"], "telephone": SITE["phone_display"], "email": SITE["email"],
           "address": SITE["address"], "url": SITE["base_url"], "openingHours": SITE["hours"]}
    scripts = f'<script type="application/ld+json">{json.dumps(org)}</script>'
    if jsonld:
        for obj in (jsonld if isinstance(jsonld, list) else [jsonld]):
            scripts += f'<script type="application/ld+json">{json.dumps(obj)}</script>'
    og = canonical("assets/images/" + (og_image or SITE["hero_image"]))
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)} | {e(SITE['business_name'])}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canonical(route)}">
<meta property="og:type" content="website"><meta property="og:title" content="{e(title)} | {e(SITE['business_name'])}">
<meta property="og:description" content="{e(desc)}"><meta property="og:image" content="{og}"><meta property="og:url" content="{canonical(route)}">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family={e(SITE['fonts']['heading'])}:wght@600;700;800&family={e(SITE['fonts']['body'])}:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{p}assets/css/styles.css"><style>:root{{{vars_css}}}</style>{scripts}</head>
<body data-prefix="{p}">
{header(depth, active)}
<main>{body}</main>
{footer(depth)}
<script>window.SITE_CONFIG={json.dumps({"name": SITE["business_name"], "whatsapp": SITE["whatsapp_number"], "email": SITE["email"]})};</script>
<script src="{p}assets/js/catalog-data.js"></script>
<script src="{p}assets/js/main.js"></script>
</body></html>"""

def crumbs(depth, trail, dark=False):
    parts = [f'<a href="{url(depth)}">Home</a>']
    for label, route in trail:
        parts.append(f'<a href="{url(depth,route)}">{e(label)}</a>' if route else e(label))
    return f'<nav class="crumbs{" dark" if dark else ""}" aria-label="Breadcrumb">' + " / ".join(parts) + "</nav>"

def breadcrumb_ld(route, trail):
    items = [{"@type": "ListItem", "position": 1, "name": "Home", "item": canonical("")}]
    for i, (label, r) in enumerate(trail, 2):
        items.append({"@type": "ListItem", "position": i, "name": label, "item": canonical(r or route)})
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": items}

def page_hero(depth, trail, title, lead):
    return f"""<section class="page-hero"><div class="wrap" style="position:relative;z-index:2">
{crumbs(depth, trail)}<h1>{e(title)}</h1><p class="lead">{e(lead)}</p></div></section>"""

def product_card(depth, p):
    cat = cat_by[p["category"]]; brand = brand_by[p["brand"]]
    msg = f"Hello {SITE['business_name']}, I am interested in {p['name']} ({p['model']}). Please share current price and availability."
    return f"""<article class="product-card reveal" data-category="{p['category']}" data-brand="{p['brand']}" data-type="{e(p['type'])}"
data-name="{e(p['name'])}" data-featured="{1 if p['featured'] else 0}" data-newest="{p['newest_rank']}">
<a class="ph" href="{url(depth,'products/'+p['slug']+'/')}"><img src="{img(depth,p['image'])}" alt="{e(p['name'])}" loading="lazy"></a>
<div class="body"><span class="tag">{e(cat['name'])} · {e(brand['name'])}</span>
<h3><a href="{url(depth,'products/'+p['slug']+'/')}">{e(p['name'])}</a></h3>
<p class="muted" style="font-size:.92rem">{e(p['summary'])}</p>
<span class="price">{e(p['price'])}</span>
<div class="card-actions"><a class="btn btn-ghost" href="{url(depth,'products/'+p['slug']+'/')}">View Details</a>
<a class="btn btn-wa" href="{wa(msg)}" target="_blank" rel="noopener">WhatsApp</a></div></div></article>"""

def cat_card(depth, c):
    return f"""<a class="cat-card reveal" href="{url(depth,'categories/'+c['slug']+'/')}">
<img src="{img(depth,c['image'])}" alt="{e(c['name'])}" loading="lazy"><div class="in">
<span class="tag">{len(products_in(c['slug']))} products</span><h3>{e(c['name'])}</h3><p>{e(c['short'])}</p>
<span class="go">Explore Category →</span></div></a>"""

def faq_acc(items):
    out = ""
    for f in items:
        out += f"""<div class="acc"><button aria-expanded="false">{e(f['q'])}<span class="chev">▾</span></button>
<div class="panel"><p>{e(f['a'])}</p></div></div>"""
    return out

def cta_final(depth):
    return f"""<section class="section"><div class="wrap"><div class="cta-final reveal">
<p class="eyebrow" style="justify-content:center">Get started</p>
<h2>Looking for Quality Products at Competitive Prices?</h2>
<p>Tell us what you need — we confirm current pricing and availability on WhatsApp, for single items and bulk orders alike.</p>
<p style="margin-top:1.8rem"><a class="btn btn-gold" href="{url(depth,'products/')}">Explore Products</a>
<a class="btn btn-light" href="{url(depth,'contact-us/')}">Contact Us</a></p></div></div></section>"""

def field(label, name, kind="text", required=False, options=None, placeholder=""):
    req = " required" if required else ""; star = " *" if required else ""
    if options is not None:
        opts = '<option value="">Select…</option>' + "".join(f'<option>{e(o)}</option>' for o in options)
        control = f'<select name="{name}" data-label="{e(label)}"{req}>{opts}</select>'
    elif kind == "textarea":
        control = f'<textarea name="{name}" data-label="{e(label)}" rows="4" placeholder="{e(placeholder)}"{req}></textarea>'
    else:
        control = f'<input type="{kind}" name="{name}" data-label="{e(label)}" placeholder="{e(placeholder)}"{req}>'
    return f'<div class="field"><label>{e(label)}{star}</label>{control}<p class="err">Please complete this field correctly.</p></div>'

def wa_form(kind, fields_html, submit_label):
    return f"""<form class="form-card" data-wa-form="{e(kind)}" novalidate>
<div class="form-grid">{fields_html}</div>
<p class="notice" style="margin-top:1.3rem">This form composes a WhatsApp message with your details — no data is stored on this website, and nothing is submitted until you press send in WhatsApp.</p>
<p style="margin-top:1.3rem;display:flex;gap:.8rem;flex-wrap:wrap">
<button class="btn btn-wa" type="submit">{e(submit_label)}</button>
<button class="btn btn-ghost" type="button" data-mailto>Send by Email Instead</button></p>
<p class="form-note muted" aria-live="polite"></p></form>"""

def write_page(route, html_text):
    path = os.path.join(ROOT, route, "index.html") if route else os.path.join(ROOT, "index.html")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(html_text)
    ROUTES.append("/" + route)

def home_page():
    d = 0
    featured = [p for p in PRODUCTS if p["featured"]][:8]
    trust = [("◆", "Quality Products", "A catalogue selected for homes, projects and trade buyers."),
             ("◎", "Competitive Prices", "Current pricing confirmed on WhatsApp for every enquiry."),
             ("▦", "Wholesale & Retail", "Single items to bulk orders, handled through one enquiry route."),
             ("✆", "Customer Support", "Real guidance on sizes, categories and availability.")]
    trust_html = "".join(f'<div><div class="ic">{i}</div><h4>{t}</h4><p>{s}</p></div>' for i, t, s in trust)
    why = [("⌂", "One catalogue, every room", "Kitchen, bathroom, laundry and surfaces — compare categories side by side instead of chasing separate suppliers."),
           ("⚖", "Guidance before you buy", "Selection guides on every category page, plus WhatsApp help with measurements and fit."),
           ("▤", "Trade-ready quotations", "Structured quote requests for dealers, contractors and builders, with quantities and categories itemised."),
           ("✓", "Honest availability", "We confirm price and stock for the exact model before you commit — no stale price lists.")]
    why_html = "".join(f'<div class="feature reveal"><div class="ic">{i}</div><h3>{t}</h3><p class="muted">{s}</p></div>' for i, t, s in why)
    brands_html = "".join(f'<a class="brand-card reveal" href="{url(d,"brands/"+b["slug"]+"/")}"><span class="brand-mark">{e(b["mark"])}</span><h3>{e(b["name"])}</h3><p class="muted">{len(brand_products(b["slug"]))} products in catalogue</p></a>' for b in BRANDS)
    gallery_html = "".join(f'<figure data-lightbox="{img(d,g["image"])}" data-caption="{e(g["caption"])}"><img src="{img(d,g["image"])}" alt="{e(g["caption"])}" loading="lazy"><figcaption>{e(g["caption"])}</figcaption></figure>' for g in GALLERY[:6])
    if SITE.get("show_testimonials") and CAT.get("testimonials"):
        testi = "".join(f'<div class="feature reveal"><p>“{e(t["quote"])}”</p><p class="muted">— {e(t["name"])}</p></div>' for t in CAT["testimonials"])
        testi_section = f'<div class="grid g3">{testi}</div>'
    else:
        testi_section = ('<div class="empty reveal"><h3>Verified customer reviews</h3>'
                         '<p class="muted">Reviews will appear here once verified customer feedback is added in the site configuration.</p></div>')
    body = f"""
<section class="hero"><div class="wrap"><div class="hero-grid">
<div><p class="eyebrow">{e(SITE['business_name'])} · {e(SITE['city'])}</p>
<h1>Quality Products. <em>Smarter Living.</em> Better Solutions.</h1>
<p class="lead">Home appliances, kitchen equipment, tiles and sanitaryware — one premium catalogue for homeowners, dealers and project buyers, with pricing confirmed personally on WhatsApp.</p>
<div class="hero-cta"><a class="btn btn-primary" href="{url(d,'products/')}">Explore Products</a>
<a class="btn btn-wa" href="{wa('Hello '+SITE['business_name']+', I have an enquiry.')}" target="_blank" rel="noopener">Contact on WhatsApp</a></div>
<div class="hero-stats"><div><b>{len(CATEGORIES)}</b><span>Product categories</span></div>
<div><b>{len(PRODUCTS)}+</b><span>Catalogue products</span></div>
<div><b>{len(BRANDS)}</b><span>Brands represented</span></div></div></div>
<div class="hero-media"><img src="{img(d,SITE['hero_image'])}" alt="Premium modern kitchen with marble island" fetchpriority="high">
<div class="hero-card"><span class="tag">Wholesale &amp; Retail</span><br><b>Bulk enquiries welcome</b>
<p class="muted" style="font-size:.9rem;margin:.3rem 0 .7rem">Dealers, contractors and builders — request a category-wise quotation.</p>
<a href="{url(d,'wholesale/')}">Explore Wholesale →</a></div></div></div>
<div class="trust">{trust_html}</div></div></section>

<section class="section"><div class="wrap">
<div class="sec-head"><div><p class="eyebrow">Categories</p><h2>Shop by Category</h2></div>
<a class="btn btn-ghost" href="{url(d,'categories/')}">View All Categories</a></div>
<div class="grid g4">{''.join(cat_card(d,c) for c in CATEGORIES)}</div></div></section>

<section class="section alt"><div class="wrap split">
<div class="media reveal"><img src="{img(d,SITE['about_image'])}" alt="{e(SITE['business_name'])} showroom" loading="lazy"></div>
<div class="reveal"><p class="eyebrow">About us</p><h2>A Home Solutions Partner, Not Just a Store</h2>
<p class="lead">We bring appliances, kitchen equipment and bathroom surfaces together under one roof, so a renovation or a trade order starts with a single conversation.</p>
<ul class="checks"><li>Retail catalogue with WhatsApp price confirmation</li>
<li>Wholesale and distribution enquiries for trade buyers</li>
<li>Category guidance on sizing, fit and selection</li></ul>
<a class="btn btn-primary" href="{url(d,'about-us/')}">Read More About Us</a></div></div></section>

<section class="section"><div class="wrap">
<div class="sec-head"><div><p class="eyebrow">Featured</p><h2>Featured Products</h2></div>
<a class="btn btn-ghost" href="{url(d,'products/')}">View Full Catalogue</a></div>
<div class="grid g4">{''.join(product_card(d,p) for p in featured)}</div></div></section>

<section><div class="wrap"><div class="promo reveal"><img src="{img(d,SITE['promo_image'])}" alt="Bright modern kitchen" loading="lazy">
<div class="in"><p class="eyebrow">Kitchen collection</p><h2>Build the Kitchen Around How You Cook</h2>
<p>Hobs, hoods and sinks chosen as a set — widths matched, finishes coordinated, extraction sized to the hob.</p>
<p style="margin-top:1.4rem"><a class="btn btn-gold" href="{url(d,'categories/kitchen-hoods/')}">Explore Kitchen Hoods</a></p></div></div></div></section>

<section class="section"><div class="wrap">
<div class="sec-head"><div><p class="eyebrow">Why choose us</p><h2>Built Around Your Enquiry</h2></div></div>
<div class="grid g4">{why_html}</div></div></section>

<section class="section alt"><div class="wrap">
<div class="sec-head"><div><p class="eyebrow">Brands</p><h2>Brands in Our Catalogue</h2></div>
<a class="btn btn-ghost" href="{url(d,'brands/')}">All Brands</a></div>
<div class="grid g4">{brands_html}</div></div></section>

<section class="section"><div class="wrap"><div class="wholesale-band reveal">
<div><p class="eyebrow">Wholesale &amp; distribution</p><h2>Wholesale Solutions for Businesses</h2>
<p>Retail shops, dealers, contractors and builders: send your categories and quantities, and receive a structured quotation conversation on WhatsApp.</p></div>
<div><a class="btn btn-gold" href="{url(d,'wholesale/')}">Explore Wholesale Services</a>
<p style="margin-top:1rem"><a href="{url(d,'request-a-quote/')}" style="color:#fff;font-weight:700">Or request a quote directly →</a></p></div>
</div></div></section>

<section class="section alt"><div class="wrap">
<div class="sec-head"><div><p class="eyebrow">Gallery</p><h2>Spaces &amp; Products</h2></div>
<a class="btn btn-ghost" href="{url(d,'gallery/')}">View Full Gallery</a></div>
<div class="gallery-grid">{gallery_html}</div></div></section>

<section class="section"><div class="wrap">
<div class="sec-head"><div><p class="eyebrow">Reviews</p><h2>What Customers Say</h2></div></div>
{testi_section}</div></section>

<section class="section alt"><div class="wrap split" style="align-items:start">
<div><p class="eyebrow">FAQ</p><h2>Questions, Answered</h2>
<p class="lead">Pricing, wholesale, ordering and availability — the essentials before you enquire.</p>
<a class="btn btn-ghost" href="{url(d,'faq/')}">View All FAQs</a></div>
<div>{faq_acc(FAQS[:5])}</div></div></section>
{cta_final(d)}"""
    write_page("", layout(d, "", "Home Appliances, Kitchen Equipment & Home Solutions",
                           SITE["description"], "home", body))

def about_page():
    d = 1
    caps = [("Product Retail", "A browsable catalogue across eight categories with personal price confirmation."),
            ("Wholesale Supply", "Category-wise quotations for shops, dealers and project buyers."),
            ("Distribution", "Regional supply conversations for businesses that need a dependable partner."),
            ("Product Consultation", "Sizing and selection guidance before you commit to a model."),
            ("Bulk Orders", "Itemised quote handling for builders, contractors and commercial buyers."),
            ("Customer Support", "WhatsApp-first support for enquiries, availability and after-order questions.")]
    caps_html = "".join(f'<div class="feature reveal"><div class="ic">◆</div><h3>{t}</h3><p class="muted">{s}</p></div>' for t, s in caps)
    story = [("The catalogue idea", "Home projects stall when appliances, kitchen equipment and bathroom surfaces live in separate shops. This business brings them into one catalogue with one enquiry route."),
             ("WhatsApp-first service", "Prices and stock move daily, so instead of a stale price list, every product carries a direct WhatsApp enquiry with the model pre-filled."),
             ("Trade and retail together", "The same catalogue serves a homeowner choosing one geyser and a dealer ordering for a shop — with a dedicated wholesale route for bulk quantities.")]
    story_html = "".join(f'<div class="t-item reveal"><span class="t-num">{i+1:02d}</span><div><h3>{t}</h3><p class="muted">{s}</p></div></div>' for i, (t, s) in enumerate(story))
    gallery_html = "".join(f'<figure data-lightbox="{img(d,g["image"])}" data-caption="{e(g["caption"])}"><img src="{img(d,g["image"])}" alt="{e(g["caption"])}" loading="lazy"><figcaption>{e(g["caption"])}</figcaption></figure>' for g in GALLERY[:3])
    body = f"""{page_hero(d,[("About Us",None)],"About Our Company","One catalogue for appliances, kitchen equipment, tiles and sanitaryware — serving retail customers and trade buyers alike.")}
<section class="section"><div class="wrap split">
<div class="media reveal"><img src="{img(d,SITE['about_image'])}" alt="{e(SITE['business_name'])} showroom" loading="lazy"></div>
<div class="reveal"><p class="eyebrow">Who we are</p><h2>Everything a Home Needs, in One Conversation</h2>
<p class="lead">{e(SITE['business_name'])} supplies gas stoves and hobs, geysers, kitchen hoods and sinks, washing machines, tiles and sanitaryware.</p>
<p class="muted">Our customers include homeowners renovating a kitchen or bathroom, dealers stocking their shops, and contractors fitting out projects. The model is simple: browse the catalogue, confirm current price and availability on WhatsApp, and order with confidence in the exact model.</p>
<ul class="checks"><li>Retail and wholesale from the same catalogue</li><li>Selection guidance on size, fit and category</li><li>Serving {e(SITE['city'])} and surrounding areas — confirm delivery on enquiry</li></ul></div></div></section>
<section class="section alt"><div class="wrap split" style="align-items:start">
<div><p class="eyebrow">Our story</p><h2>How We Work</h2><p class="lead">Replace this sample narrative with your verified company history before launch.</p></div>
<div class="timeline">{story_html}</div></div></section>
<section class="section"><div class="wrap"><div class="grid g2">
<div class="feature reveal"><div class="ic">◎</div><h3>Our Mission</h3><p class="muted">Make quality home products easy to discover, compare and enquire about — with honest pricing confirmed personally for every order.</p></div>
<div class="feature reveal"><div class="ic">◇</div><h3>Our Vision</h3><p class="muted">To be the first name homeowners and trade buyers think of when a kitchen, bathroom or laundry project begins.</p></div>
</div></div></section>
<section class="section alt"><div class="wrap">
<div class="sec-head"><div><p class="eyebrow">Capabilities</p><h2>What We Do</h2></div></div>
<div class="grid g3">{caps_html}</div></div></section>
<section class="section"><div class="wrap">
<div class="sec-head"><div><p class="eyebrow">Gallery</p><h2>A Look Inside</h2></div>
<a class="btn btn-ghost" href="{url(d,'gallery/')}">Full Gallery</a></div>
<div class="gallery-grid">{gallery_html}</div></div></section>
{cta_final(d)}"""
    write_page("about-us/", layout(d, "about-us/", "About Us",
               f"About {SITE['business_name']} — home appliances, kitchen equipment, tiles, sanitaryware, wholesale and retail.",
               "about", body, jsonld=breadcrumb_ld("about-us/", [("About Us", "about-us/")])))

def products_page():
    d = 1
    types = sorted({p["type"] for p in PRODUCTS})
    cat_opts = "".join(f'<option value="{c["slug"]}">{e(c["name"])}</option>' for c in CATEGORIES)
    brand_opts = "".join(f'<option value="{b["slug"]}">{e(b["name"])}</option>' for b in BRANDS)
    type_opts = "".join(f'<option>{e(t)}</option>' for t in types)
    shortcuts = "".join(f'<a class="chip" href="{url(d,"categories/"+c["slug"]+"/")}">{e(c["name"])}</a>' for c in CATEGORIES)
    body = f"""{page_hero(d,[("Products",None)],"Explore Our Products","Discover our range of quality products and practical solutions. Prices are confirmed on WhatsApp for the exact model and quantity.")}
<section class="section"><div class="wrap">
<div class="chips">{shortcuts}</div>
<div class="filters" role="search" aria-label="Product filters">
<div><label for="fCategory">Category</label><select id="fCategory"><option value="">All categories</option>{cat_opts}</select></div>
<div><label for="fBrand">Brand</label><select id="fBrand"><option value="">All brands</option>{brand_opts}</select></div>
<div><label for="fType">Product type</label><select id="fType"><option value="">All types</option>{type_opts}</select></div>
<div><label for="fSort">Sort by</label><select id="fSort"><option value="featured">Featured</option><option value="newest">Newest</option><option value="az">Alphabetical (A–Z)</option></select></div>
</div>
<p style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:1rem">
<b id="resultCount" aria-live="polite"></b><button class="chip" id="filterReset" type="button">Reset filters</button></p>
<div class="grid g4" id="productGrid">{''.join(product_card(d,p) for p in PRODUCTS)}</div>
<div class="empty" id="productEmpty" style="display:none"><h3>No products match those filters</h3>
<p class="muted">Try a different category or brand — or ask us on WhatsApp, we may stock it.</p>
<a class="btn btn-wa" href="{wa('Hello '+SITE['business_name']+', I am looking for a product not listed in your catalogue.')}" target="_blank" rel="noopener">Ask on WhatsApp</a></div>
<nav class="pagination" id="pagination" aria-label="Product pages"></nav>
</div></section>
<section class="section alt"><div class="wrap split">
<div><p class="eyebrow">Can't find it?</p><h2>Ask About Products Not Listed</h2>
<p class="lead">Our catalogue shows selected lines. Tell us the product or model you need and we will confirm sourcing, price and availability.</p></div>
<div><a class="btn btn-wa" href="{wa('Hello '+SITE['business_name']+', I am looking for a product not listed in your catalogue.')}" target="_blank" rel="noopener">WhatsApp Enquiry</a>
<a class="btn btn-ghost" href="{url(d,'request-a-quote/')}">Request a Quote</a></div></div></section>"""
    write_page("products/", layout(d, "products/", "All Products",
               "Browse gas hobs, geysers, kitchen hoods, sinks, washing machines, tiles and sanitaryware. Filter by category, brand and type.",
               "products", body, jsonld=breadcrumb_ld("products/", [("Products", "products/")])))

def categories_page():
    d = 1
    cards = ""
    for c in CATEGORIES:
        cards += f"""<a class="cat-card reveal" href="{url(d,'categories/'+c['slug']+'/')}" style="min-height:340px">
<img src="{img(d,c['image'])}" alt="{e(c['name'])}" loading="lazy"><div class="in">
<span class="tag">{len(products_in(c['slug']))} products</span><h3>{e(c['name'])}</h3><p>{e(c['short'])}</p>
<span class="go">Explore Category →</span></div></a>"""
    body = f"""{page_hero(d,[("Categories",None)],"Explore Our Product Categories","Eight focused ranges covering cooking, hot water, extraction, laundry and bathroom surfaces.")}
<section class="section"><div class="wrap"><div class="grid g4">{cards}</div></div></section>
{cta_final(d)}"""
    write_page("categories/", layout(d, "categories/", "Product Categories",
               "Gas stoves and hobs, geysers, kitchen hoods, sinks, washing machines, tiles and sanitaryware categories.",
               "categories", body, jsonld=breadcrumb_ld("categories/", [("Categories", "categories/")])))

def category_page(c):
    d = 2; route = f"categories/{c['slug']}/"
    items = products_in(c["slug"])
    related = [x for x in CATEGORIES if x["slug"] != c["slug"]][:4]
    sub = "".join(f'<span class="pill">{e(s)}</span>' for s in c["subcategories"])
    body = f"""{page_hero(d,[("Categories","categories/"),(c['name'],None)],c['name'],c['short'])}
<section class="section"><div class="wrap split">
<div class="reveal"><p class="eyebrow">Category guide</p><h2>Choosing {e(c['name'])}</h2>
<p class="lead">{e(c['guide'])}</p><div class="meta-row">{sub}</div>
<p><a class="btn btn-wa" href="{wa('Hello '+SITE['business_name']+', I need help choosing from '+c['name']+'.')}" target="_blank" rel="noopener">Get Selection Help</a></p></div>
<div class="media reveal"><img src="{img(d,c['image'])}" alt="{e(c['name'])}" loading="lazy"></div></div></section>
<section class="section alt"><div class="wrap">
<div class="sec-head"><div><p class="eyebrow">In this category</p><h2>{e(c['name'])} Products</h2></div>
<a class="btn btn-ghost" href="{url(d,'products/')}?category={c['slug']}">Filter in Full Catalogue</a></div>
<div class="grid g3">{''.join(product_card(d,p) for p in items)}</div></div></section>
<section class="section"><div class="wrap">
<div class="sec-head"><div><p class="eyebrow">Keep exploring</p><h2>Related Categories</h2></div></div>
<div class="grid g4">{''.join(cat_card(d,x) for x in related)}</div></div></section>
<section><div class="wrap"><div class="wholesale-band reveal">
<div><h2>Need {e(c['name'])} in Bulk?</h2><p>Request category pricing and availability for retail or project quantities.</p></div>
<div><a class="btn btn-gold" href="{url(d,'request-a-quote/')}">Request a Quote</a></div></div></div></section>
{cta_final(d)}"""
    write_page(route, layout(d, route, c["name"], c["short"], "categories", body, og_image=c["image"],
               jsonld=breadcrumb_ld(route, [("Categories", "categories/"), (c["name"], route)])))

def product_page(p):
    d = 2; route = f"products/{p['slug']}/"
    cat = cat_by[p["category"]]; brand = brand_by[p["brand"]]
    gallery = [p["image"]] + p["gallery"]
    thumbs = "".join(f'<button type="button" class="{"on" if i==0 else ""}" data-full="{img(d,g)}" data-alt="{e(p["name"])} view {i+1}" aria-label="View image {i+1}"><img src="{img(d,g)}" alt="" loading="lazy"></button>' for i, g in enumerate(gallery))
    feats = "".join(f'<div class="feature reveal"><div class="ic">✓</div><h4>{e(f)}</h4></div>' for f in p["features"])
    specs = "".join(f"<tr><th>{e(k)}</th><td>{e(v)}</td></tr>" for k, v in p["specs"].items())
    related = [x for x in PRODUCTS if x["category"] == p["category"] and x["slug"] != p["slug"]]
    if len(related) < 3:
        related += [x for x in PRODUCTS if x["slug"] != p["slug"] and x not in related][:3 - len(related)]
    msg = f"Hello {SITE['business_name']}, I am interested in {p['name']} ({p['model']}). Please share current price and availability."
    gal_html = "".join(f'<figure data-lightbox="{img(d,g)}" data-caption="{e(p["name"])}"><img src="{img(d,g)}" alt="{e(p["name"])}" loading="lazy"><figcaption>{e(p["name"])}</figcaption></figure>' for g in gallery)
    prod_ld = {"@context": "https://schema.org", "@type": "Product", "name": p["name"], "model": p["model"],
               "brand": {"@type": "Brand", "name": brand["name"]}, "category": cat["name"],
               "description": p["summary"], "image": canonical("assets/images/" + p["image"])}
    body = f"""
<section class="section" style="padding-top:2.2rem"><div class="wrap">
{crumbs(d,[("Products","products/"),(cat['name'],"categories/"+cat['slug']+"/"),(p['name'],None)],dark=True)}
<div class="pd-grid">
<div><div class="pd-main" id="pdMain" data-lightbox="{img(d,p['image'])}" data-caption="{e(p['name'])}" role="button" aria-label="Zoom product image" tabindex="0">
<img id="pdMainImg" src="{img(d,p['image'])}" alt="{e(p['name'])}"></div>
<div class="thumbs">{thumbs}</div></div>
<div><span class="tag">{e(cat['name'])}</span><h1 style="font-size:clamp(2rem,3.6vw,3rem)">{e(p['name'])}</h1>
<div class="meta-row"><span class="pill">Brand: {e(brand['name'])}</span><span class="pill">Model: {e(p['model'])}</span><span class="pill">{e(p['type'])}</span></div>
<p class="lead">{e(p['summary'])}</p>
<p class="price" style="font-size:1.5rem">{e(p['price'])}</p>
<p class="muted">Availability and current pricing are confirmed on WhatsApp for this exact model.</p>
<p style="display:flex;gap:.8rem;flex-wrap:wrap;margin-top:1.4rem">
<a class="btn btn-wa" href="{wa(msg)}" target="_blank" rel="noopener">WhatsApp Enquiry</a>
<a class="btn btn-primary" href="{url(d,'request-a-quote/')}">Request a Quote</a>
<a class="btn btn-ghost" href="tel:{e(SITE['phone_tel'])}">☎ Call</a></p>
<ul class="checks"><li>Price confirmed before you commit</li><li>Wholesale quantities welcome</li><li>Selection help on measurements and fit</li></ul>
</div></div></div></section>
<section class="section alt"><div class="wrap split" style="align-items:start">
<div><p class="eyebrow">Description</p><h2>About This Product</h2><p class="muted">{e(p['description'])}</p>
<h3 style="margin-top:2rem">Technical Specifications</h3>
<table class="spec-table">{specs}</table>
<p class="muted" style="font-size:.88rem;margin-top:.8rem">Sample specifications for template demonstration — confirm the exact model's verified specifications before ordering.</p></div>
<div><p class="eyebrow">Features</p><h2>Features &amp; Benefits</h2><div class="grid g2">{feats}</div></div>
</div></section>
<section class="section"><div class="wrap">
<div class="sec-head"><div><p class="eyebrow">Gallery</p><h2>Product Gallery</h2></div></div>
<div class="gallery-grid">{gal_html}</div></div></section>
<section class="section alt"><div class="wrap split" style="align-items:start">
<div><p class="eyebrow">Product FAQ</p><h2>Before You Enquire</h2></div>
<div>{faq_acc([FAQS[2],FAQS[3],FAQS[4]])}</div></div></section>
<section class="section"><div class="wrap">
<div class="sec-head"><div><p class="eyebrow">Related</p><h2>You May Also Like</h2></div></div>
<div class="grid g3">{''.join(product_card(d,x) for x in related[:3])}</div></div></section>
{cta_final(d)}"""
    write_page(route, layout(d, route, p["name"], p["summary"], "products", body, og_image=p["image"],
               jsonld=[prod_ld, breadcrumb_ld(route, [("Products", "products/"), (cat["name"], "categories/" + cat["slug"] + "/"), (p["name"], route)])]))

def brands_page():
    d = 1
    cards = "".join(f"""<a class="brand-card reveal" href="{url(d,'brands/'+b['slug']+'/')}">
<span class="brand-mark">{e(b['mark'])}</span><h3>{e(b['name'])}</h3><p class="muted">{e(b['description'])}</p>
<p class="price">{len(brand_products(b['slug']))} products</p></a>""" for b in BRANDS)
    body = f"""{page_hero(d,[("Brands",None)],"Brands We Work With","The brands represented in our catalogue. Replace these demo entries with your verified brand list before launch.")}
<section class="section"><div class="wrap"><div class="grid g4">{cards}</div>
<p class="notice" style="margin-top:2rem">Brand names shown in this template are demo entries. Listing a brand here does not imply an official partnership or authorised dealership unless verified and stated by the business.</p>
</div></section>{cta_final(d)}"""
    write_page("brands/", layout(d, "brands/", "Brands", "Brands represented in the catalogue, with products by brand.",
               "brands", body, jsonld=breadcrumb_ld("brands/", [("Brands", "brands/")])))

def brand_page(b):
    d = 2; route = f"brands/{b['slug']}/"
    items = brand_products(b["slug"])
    cats = sorted({cat_by[p["category"]]["name"] for p in items})
    body = f"""{page_hero(d,[("Brands","brands/"),(b['name'],None)],b['name'],b['description'])}
<section class="section"><div class="wrap split">
<div class="reveal" style="text-align:center"><span class="brand-mark" style="width:130px;height:130px;font-size:3.4rem;border-radius:36px">{e(b['mark'])}</span>
<h2>{e(b['name'])}</h2><p class="muted">{len(items)} products in our catalogue</p></div>
<div class="reveal"><p class="eyebrow">Brand introduction</p><h2>{e(b['name'])} in Our Catalogue</h2>
<p class="lead">{e(b['description'])}</p>
<p class="muted">Categories available: {e(', '.join(cats))}. Pricing and availability for every model are confirmed on WhatsApp.</p>
<a class="btn btn-wa" href="{wa('Hello '+SITE['business_name']+', I am interested in '+b['name']+' products.')}" target="_blank" rel="noopener">Enquire About {e(b['name'])}</a></div>
</div></section>
<section class="section alt"><div class="wrap">
<div class="sec-head"><div><p class="eyebrow">Products</p><h2>{e(b['name'])} Products</h2></div>
<a class="btn btn-ghost" href="{url(d,'products/')}?brand={b['slug']}">Filter in Full Catalogue</a></div>
<div class="grid g3">{''.join(product_card(d,p) for p in items)}</div></div></section>
{cta_final(d)}"""
    write_page(route, layout(d, route, b["name"] + " Products", b["description"], "brands", body,
               jsonld=breadcrumb_ld(route, [("Brands", "brands/"), (b["name"], route)])))

def services_page():
    d = 1
    blocks = ""
    for i, s in enumerate(SERVICES):
        flip = ' style="direction:rtl"' if i % 2 else ""
        benefits = "".join(f"<li>{e(x)}</li>" for x in s["benefits"])
        blocks += f"""<section class="section{' alt' if i%2 else ''}"><div class="wrap split"{flip}>
<div class="media reveal" style="direction:ltr"><img src="{img(d,s['image'])}" alt="{e(s['name'])}" loading="lazy"></div>
<div class="reveal" style="direction:ltr"><p class="eyebrow">Service {i+1:02d}</p><h2>{e(s['name'])}</h2>
<p class="lead">{e(s['description'])}</p><ul class="checks">{benefits}</ul>
<a class="btn btn-wa" href="{wa('Hello '+SITE['business_name']+', I have an enquiry about '+s['name']+'.')}" target="_blank" rel="noopener">Enquire on WhatsApp</a></div>
</div></section>"""
    body = page_hero(d, [("Services", None)], "Our Services",
                     "Retail, wholesale, distribution and consultation — only the services this business actually offers, editable in config.") + blocks + cta_final(d)
    write_page("services/", layout(d, "services/", "Our Services",
               "Product retail, wholesale supply, distribution, consultation and bulk orders.",
               "services", body, jsonld=breadcrumb_ld("services/", [("Services", "services/")])))

def wholesale_page():
    d = 1
    who = ["Retail Shops", "Dealers", "Contractors", "Builders", "Developers", "Commercial Buyers", "Distributors"]
    who_html = "".join(f'<div class="feature reveal"><div class="ic">▦</div><h4>{w}</h4></div>' for w in who)
    why = [("Category-wise quotations", "Send categories and quantities; receive structured pricing per line."),
           ("One point of contact", "A single WhatsApp thread for quote, confirmation and follow-up."),
           ("Mixed-category orders", "Combine hobs, geysers, tiles and sanitaryware in one bulk enquiry."),
           ("Repeat-order friendly", "Reorder the same lines quickly from your previous enquiry thread.")]
    why_html = "".join(f'<div class="feature reveal"><div class="ic">✓</div><h3>{t}</h3><p class="muted">{s}</p></div>' for t, s in why)
    fields = (field("Business Name", "business", required=True) + field("Contact Person", "person", required=True)
              + field("Phone Number", "phone", "tel", required=True) + field("Email", "email", "email")
              + field("City", "city", required=True)
              + field("Product Category", "category", options=[c["name"] for c in CATEGORIES] + ["Multiple categories"], required=True)
              + field("Estimated Quantity", "quantity", required=True, placeholder="e.g. 50 units")
              + f'<div class="field full"><label>Requirements</label><textarea name="requirements" data-label="Requirements" rows="4" placeholder="Models, sizes, delivery city, timeline…"></textarea><p class="err">Please complete this field.</p></div>')
    body = f"""{page_hero(d,[("Wholesale",None)],"Wholesale Solutions for Businesses","Bulk supply for shops, dealers, contractors and project buyers — with quotations handled personally on WhatsApp.")}
<section class="section"><div class="wrap split">
<div class="reveal"><p class="eyebrow">Wholesale</p><h2>Supply That Scales With Your Business</h2>
<p class="lead">Whether you stock a retail shop or fit out a housing project, our wholesale route turns a category list into a clear quotation conversation.</p>
<ul class="checks"><li>Eight product categories in one enquiry</li><li>Quantities and models itemised per line</li><li>Pricing confirmed before commitment</li></ul></div>
<div class="media reveal"><img src="{img(d,'showroom.jpg')}" alt="Wholesale home solutions showroom" loading="lazy"></div></div></section>
<section class="section alt"><div class="wrap">
<div class="sec-head"><div><p class="eyebrow">Bulk categories</p><h2>Products for Bulk Purchasing</h2></div></div>
<div class="grid g4">{''.join(cat_card(d,c) for c in CATEGORIES)}</div></div></section>
<section class="section"><div class="wrap">
<div class="sec-head"><div><p class="eyebrow">Who we serve</p><h2>Built for Trade Buyers</h2></div></div>
<div class="grid g4">{who_html}</div>
<div class="grid g4" style="margin-top:1.4rem">{why_html}</div></div></section>
<section class="section alt"><div class="wrap split" style="align-items:start">
<div><p class="eyebrow">Bulk enquiry</p><h2>Request Wholesale Pricing</h2>
<p class="lead">Complete the form and your enquiry opens in WhatsApp, ready to send. Prefer email? Use the email option inside the form.</p></div>
<div>{wa_form("Wholesale enquiry", fields, "Send via WhatsApp")}</div></div></section>"""
    write_page("wholesale/", layout(d, "wholesale/", "Wholesale & Distribution",
               "Wholesale home appliances, kitchen equipment, tiles and sanitaryware for dealers, contractors and builders.",
               "services", body, jsonld=breadcrumb_ld("wholesale/", [("Wholesale", "wholesale/")])))

def gallery_page():
    d = 1
    filters = ["All"] + sorted({g["filter"] for g in GALLERY})
    chips = "".join(f'<button type="button" class="chip{" on" if f=="All" else ""}" data-gallery-filter="{e(f)}">{e(f)}</button>' for f in filters)
    items = "".join(f'<figure data-gallery-item="{e(g["filter"])}" data-lightbox="{img(d,g["image"])}" data-caption="{e(g["caption"])}"><img src="{img(d,g["image"])}" alt="{e(g["caption"])}" loading="lazy"><figcaption>{e(g["caption"])} · {e(g["filter"])}</figcaption></figure>' for g in GALLERY)
    body = f"""{page_hero(d,[("Gallery",None)],"Gallery","Kitchens, bathrooms, products and showroom spaces. Demo photography — replace with the business's own photos before launch.")}
<section class="section"><div class="wrap"><div class="chips">{chips}</div>
<div class="gallery-grid">{items}</div></div></section>{cta_final(d)}"""
    write_page("gallery/", layout(d, "gallery/", "Gallery", "Kitchen, bathroom, product and showroom gallery.",
               "", body, jsonld=breadcrumb_ld("gallery/", [("Gallery", "gallery/")])))

def faq_page():
    d = 1
    groups = []
    for f in FAQS:
        if f["group"] not in groups: groups.append(f["group"])
    sections = ""
    for g in groups:
        sections += f'<div class="faq-group"><h2 style="font-size:1.6rem">{e(g)}</h2>{faq_acc([f for f in FAQS if f["group"]==g])}</div>'
    body = f"""{page_hero(d,[("FAQ",None)],"Frequently Asked Questions","Pricing, wholesale, ordering, delivery and support — searchable answers.")}
<section class="section"><div class="wrap" style="max-width:900px">
<div class="field" style="margin-bottom:2.2rem"><label for="faqSearch">Search questions</label>
<input id="faqSearch" type="search" placeholder="Try “wholesale”, “price”, “delivery”…"></div>
{sections}
<div class="empty" id="faqEmpty" style="display:none"><h3>No matching questions</h3>
<p class="muted">Ask us directly on WhatsApp and we will help.</p>
<a class="btn btn-wa" href="{wa('Hello '+SITE['business_name']+', I have a question.')}" target="_blank" rel="noopener">Ask on WhatsApp</a></div>
</div></section>{cta_final(d)}"""
    write_page("faq/", layout(d, "faq/", "Frequently Asked Questions",
               "Answers about products, pricing, wholesale, ordering, delivery and support.",
               "", body, jsonld=breadcrumb_ld("faq/", [("FAQ", "faq/")])))

def contact_page():
    d = 1
    fields = (field("Your Name", "name", required=True) + field("Phone Number", "phone", "tel", required=True)
              + field("Email", "email", "email") + field("Subject", "subject", required=True)
              + field("Product Category", "category", options=[c["name"] for c in CATEGORIES] + ["General enquiry"])
              + f'<div class="field full"><label>Message *</label><textarea name="message" data-label="Message" rows="4" required placeholder="How can we help?"></textarea><p class="err">Please complete this field.</p></div>')
    maps_q = urllib.parse.quote(SITE["address"])
    cards = [("☎", "Phone", SITE["phone_display"], "tel:" + SITE["phone_tel"]),
             ("✆", "WhatsApp", SITE["phone_display"], wa("Hello " + SITE["business_name"] + ", I have an enquiry.")),
             ("✉", "Email", SITE["email"], "mailto:" + SITE["email"]),
             ("🕘", "Business Hours", SITE["hours"], None)]
    cards_html = "".join(f'<div class="contact-card reveal"><div class="ic">{i}</div><h4>{t}</h4>' +
                         (f'<p><a href="{e(link)}">{e(v)}</a></p>' if link else f'<p class="muted">{e(v)}</p>') + "</div>"
                         for i, t, v, link in cards)
    body = f"""{page_hero(d,[("Contact Us",None)],"Let's Talk About What You Need","WhatsApp is fastest — or send the form and it opens in WhatsApp with your message ready.")}
<section class="section"><div class="wrap"><div class="grid g4">{cards_html}</div>
<div class="split" style="margin-top:2.5rem;align-items:start">
<div>{wa_form("Contact enquiry", fields, "Send via WhatsApp")}</div>
<div><div class="map-box"><div><p style="font-size:2.4rem">📍</p><h3>{e(SITE['business_name'])}</h3>
<p class="muted">{e(SITE['address'])}</p>
<p><a class="btn btn-primary" href="https://www.google.com/maps/search/?api=1&query={maps_q}" target="_blank" rel="noopener">Get Directions</a></p>
<p class="muted" style="font-size:.88rem">Map opens in Google Maps using the address from site configuration.</p></div></div>
<div class="contact-card" style="margin-top:1.4rem"><h4>Follow Us</h4>
<p><a href="{e(SITE['socials']['facebook'])}" target="_blank" rel="noopener">Facebook</a> ·
<a href="{e(SITE['socials']['instagram'])}" target="_blank" rel="noopener">Instagram</a> ·
<a href="{e(SITE['socials']['youtube'])}" target="_blank" rel="noopener">YouTube</a></p></div></div>
</div></div></section>"""
    write_page("contact-us/", layout(d, "contact-us/", "Contact Us",
               f"Contact {SITE['business_name']} by WhatsApp, phone or email for product and wholesale enquiries.",
               "contact", body, jsonld=breadcrumb_ld("contact-us/", [("Contact Us", "contact-us/")])))

def quote_page():
    d = 1
    fields = (field("Full Name", "name", required=True) + field("Company Name (optional)", "company")
              + field("Phone Number", "phone", "tel", required=True) + field("WhatsApp Number", "whatsapp", "tel", required=True)
              + field("Email Address", "email", "email") + field("City", "city", required=True)
              + field("Product Category", "category", options=[c["name"] for c in CATEGORIES] + ["Multiple categories"], required=True)
              + field("Product Name or Model", "product", placeholder="e.g. model number or description")
              + field("Required Quantity", "quantity", required=True, placeholder="e.g. 1, 10, 100")
              + f'<div class="field full"><label>Additional Requirements</label><textarea name="requirements" data-label="Additional Requirements" rows="4" placeholder="Sizes, colours, delivery city, timeline…"></textarea><p class="err">Please complete this field.</p></div>')
    body = f"""{page_hero(d,[("Request a Quote",None)],"Request a Product Quote","Tell us what products you need and our team will help you with pricing and availability.")}
<section class="section"><div class="wrap split" style="align-items:start">
<div><p class="eyebrow">How it works</p><h2>From Enquiry to Quotation</h2>
<div class="timeline">
<div class="t-item"><span class="t-num">01</span><div><h3>Send your requirements</h3><p class="muted">Complete the form — it opens in WhatsApp with everything pre-filled.</p></div></div>
<div class="t-item"><span class="t-num">02</span><div><h3>We confirm price &amp; availability</h3><p class="muted">For the exact model and quantity, including wholesale pricing where relevant.</p></div></div>
<div class="t-item"><span class="t-num">03</span><div><h3>You decide</h3><p class="muted">No obligation and nothing charged on this website.</p></div></div></div>
<p class="notice">Attachments: after WhatsApp opens, you can attach photos or a list in the chat before sending.</p></div>
<div>{wa_form("Quote request", fields, "Request Quote via WhatsApp")}</div>
</div></section>"""
    write_page("request-a-quote/", layout(d, "request-a-quote/", "Request a Quote",
               "Request pricing and availability for home appliances, kitchen equipment, tiles and sanitaryware.",
               "", body, jsonld=breadcrumb_ld("request-a-quote/", [("Request a Quote", "request-a-quote/")])))

def legal_page(route, title, sections):
    d = 1
    body_sections = "".join(f"<h2>{e(t)}</h2>" + "".join(f"<p>{e(p)}</p>" for p in paras) for t, paras in sections)
    body = f"""{page_hero(d,[(title,None)],title,"Template wording — review and adapt with the business's actual policies before launch.")}
<section class="section"><div class="wrap legal">
<p class="notice">This is generic template text for [{e(SITE['business_name'])}]. Replace bracketed placeholders and confirm every statement matches the business's real practices and applicable law before publishing.</p>
{body_sections}
<h2>Contact</h2><p>Questions about this page: {e(SITE['email'])} · {e(SITE['phone_display'])} · {e(SITE['address'])}.</p>
</div></section>"""
    write_page(route, layout(d, route, title, title + " for " + SITE["business_name"] + ".", "", body,
               jsonld=breadcrumb_ld(route, [(title, route)])))

def not_found_page():
    d = 0
    body = f"""<section class="notfound"><div class="wrap">
<p class="big">4<span>0</span>4</p><h1 style="font-size:clamp(2rem,4vw,3rem)">Page Not Found</h1>
<p class="lead" style="margin-inline:auto">The page you are looking for may have moved, or the product may have been renamed in the catalogue.</p>
<p style="margin-top:2rem"><a class="btn btn-primary" href="{url(d)}">Back to Homepage</a>
<a class="btn btn-ghost" href="{url(d,'products/')}">Explore Products</a></p></div></section>"""
    open(os.path.join(ROOT, "404.html"), "w", encoding="utf-8").write(
        layout(d, "404.html", "Page Not Found", "The requested page could not be found.", "", body))
    ROUTES.append("/404.html")

def main():
    # Clean previously generated page folders (config/assets/source files are kept).
    for name in ["about-us", "products", "categories", "brands", "services", "wholesale", "gallery",
                 "faq", "contact-us", "request-a-quote", "privacy-policy", "terms-and-conditions"]:
        shutil.rmtree(os.path.join(ROOT, name), ignore_errors=True)
    # Generated catalogue data for search
    data = {"products": [{k: p[k] for k in ("slug", "name", "model", "type", "category", "brand", "image")} for p in PRODUCTS],
            "categories": [{k: c[k] for k in ("slug", "name", "image")} for c in CATEGORIES],
            "brands": [{k: b[k] for k in ("slug", "name", "mark")} for b in BRANDS]}
    open(os.path.join(ROOT, "assets/js/catalog-data.js"), "w").write(
        "/* Generated by build.py from config/catalog.json — do not edit. */\nwindow.CATALOG_DATA=" + json.dumps(data) + ";\n")
    home_page(); about_page(); products_page(); categories_page()
    for c in CATEGORIES: category_page(c)
    for p in PRODUCTS: product_page(p)
    brands_page()
    for b in BRANDS: brand_page(b)
    services_page(); wholesale_page(); gallery_page(); faq_page(); contact_page(); quote_page()
    legal_page("privacy-policy/", "Privacy Policy", [
        ("Information We Collect", ["When you contact [Business Name] through WhatsApp, phone or email, we receive the details you choose to share, such as your name, phone number, city and product requirements.", "This website itself does not run accounts or checkout, and its forms compose a WhatsApp or email message on your device rather than storing submissions on a server. [Confirm analytics/cookies if added.]"]),
        ("How We Use Information", ["We use enquiry details to respond with pricing and availability, prepare quotations, and follow up on orders you place with us."]),
        ("Sharing", ["We do not sell personal information. [State any delivery partners, payment providers or platforms that receive data.]"]),
        ("Retention & Your Rights", ["[State how long enquiry records are kept and how customers can request correction or deletion.]"])])
    legal_page("terms-and-conditions/", "Terms & Conditions", [
        ("Website Use", ["This website presents the product catalogue of [Business Name]. Content is provided for information and enquiry purposes."]),
        ("Product Information", ["Product descriptions, images and specifications are indicative; confirm the exact model's verified specifications before ordering. [State image/colour disclaimer if applicable.]"]),
        ("Pricing & Availability", ["Prices shown as “Request Price” are confirmed personally at enquiry time. Quotations are valid for [state validity period] unless otherwise stated, and availability is confirmed before any order is accepted."]),
        ("Enquiries & Orders", ["Submitting an enquiry through WhatsApp or email does not create a binding order. An order is confirmed only when [Business Name] confirms it in writing. [Add payment, delivery, returns and warranty terms that reflect actual policy.]"]),
        ("Intellectual Property", ["Website text, layout and branding belong to [Business Name] or its licensors. Brand names belong to their respective owners; listing a brand does not imply official partnership unless stated."]),
        ("Limitation of Liability", ["[State liability terms reviewed for the business's jurisdiction.]"])])
    not_found_page()
    today = datetime.date.today().isoformat()
    urls = "".join(f"<url><loc>{canonical(r.lstrip('/'))}</loc><lastmod>{today}</lastmod></url>"
                   for r in ROUTES if not r.endswith("404.html"))
    open(os.path.join(ROOT, "sitemap.xml"), "w").write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + urls + "</urlset>\n")
    open(os.path.join(ROOT, "robots.txt"), "w").write(
        "User-agent: *\nAllow: /\nSitemap: " + canonical("sitemap.xml") + "\n")
    print(f"Built {len(ROUTES)} pages:")
    for r in ROUTES: print(" ", r)

if __name__ == "__main__":
    main()
