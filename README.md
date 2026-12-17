# Premium Multi-Page Home Solutions Website Template

A reusable, premium, fully responsive **static multi-page** website for home
appliances, kitchen equipment, tiles/sanitaryware and wholesale businesses.
Every page is a real folder with `index.html` (clean URLs) — no single-page
anchors, no hash routing. WhatsApp-first enquiries throughout.

> **This is a demo template.** "Nova Home Solutions", the phone/WhatsApp
> number, address, brands (Aurelia, Nordhaus, Velora, CasaLine), products,
> models, specifications and photography are sample data. Replace everything
> with the client's verified details before launch. There are deliberately
> **no fake testimonials, history, certifications, dealer claims, delivery or
> warranty promises** — testimonials render as an honest empty state until
> verified reviews are added in config.

## Open / preview it

Extract the ZIP first (do not open pages from inside the ZIP), then open
**`index.html`** in your browser. Every internal link points to an explicit
`index.html` file, so all pages, buttons and menus work straight from the
extracted folder — no server needed. For a local server instead, run
`python3 -m http.server` in this folder and open `http://localhost:8000`.

## Customize for a new business (the whole workflow)

1. Edit **`config/site.config.json`** — business name, logo text, colours,
   fonts, phone, WhatsApp number, email, address, hours, socials,
   announcement, hero/about/promo images, and `base_url` (the final domain,
   used for canonical/OG/sitemap URLs).
2. Edit **`config/catalog.json`** — categories, products (slug, name,
   category, brand, model, type, image, gallery, summary, features, specs,
   featured flag), brands, services, FAQs, gallery, testimonials.
   Add/remove entries freely; pages, mega menu, search data, filters and the
   sitemap all regenerate from this file.
3. Replace photos in **`assets/images/`** with the client's own (keep the
   same filenames, or update the filenames in config). Demo photo sources
   are recorded in `assets/images/SOURCES.md`.
4. Rebuild:

   ```sh
   python3 build.py
   ```

   Stdlib only, no dependencies. It regenerates every page, `sitemap.xml`,
   `robots.txt`, `404.html` and `assets/js/catalog-data.js`. Never edit the
   generated HTML by hand — edit config and rebuild.
5. Review the Privacy Policy / Terms pages (generic template wording with
   bracketed placeholders) and the FAQ answers so they match the business's
   real policies.

To enable testimonials: set `"show_testimonials": true` in
`site.config.json` and add verified entries (`{"quote": "...", "name": "..."}`)
to `testimonials` in `catalog.json`, then rebuild.

## Page inventory (38 pages with demo data)

| Route | Page |
|---|---|
| `/` | Home — hero, trust bar, categories, about, featured products, promo, why-us, brands, wholesale, gallery, reviews, FAQ preview, CTA |
| `/about-us/` | About — story, mission/vision, capabilities, gallery |
| `/products/` | Catalogue — category/brand/type filters, sort, pagination, result count |
| `/categories/` + `/categories/<slug>/` ×8 | Category directory + category pages with selection guide |
| `/products/<slug>/` ×12 | Product detail — gallery, thumbs, lightbox zoom, specs, related, FAQ |
| `/brands/` + `/brands/<slug>/` ×4 | Brand directory + brand pages |
| `/services/` | Services editorial page |
| `/wholesale/` | Wholesale & distribution + bulk enquiry form |
| `/gallery/` | Filterable masonry gallery + lightbox |
| `/faq/` | Searchable grouped FAQ accordion |
| `/contact-us/` | Contact cards, form, Google Maps directions link |
| `/request-a-quote/` | Quote form with validation |
| `/privacy-policy/`, `/terms-and-conditions/` | Legal template pages |
| `/404.html` | Custom error page |
| `/sitemap.xml`, `/robots.txt` | SEO files |

## Forms — honest behaviour

There is no backend. Contact, quote and wholesale forms validate in the
browser, then **compose a pre-filled WhatsApp message** (or an email via the
"Send by Email Instead" button). The visitor presses send in WhatsApp/email;
the site never claims a submission happened. To add a real backend later,
point the forms at a form service/CRM endpoint and update the notice text.

## Design system

- Palette (configurable in `site.config.json`): primary `#101B2A`,
  secondary `#2457C5`, background `#F7F8FA`, surface `#FFFFFF`, text
  `#17212F`, muted `#697586`, accent `#C99B55`, borders `#E7EAF0` — injected
  as CSS variables on every page.
- Manrope headings (600/700/800), Inter body/UI, fluid `clamp()` type scale.
- Sticky glass header, announcement bar, category mega menu with thumbnails,
  search overlay, mobile slide-out nav, reveal-on-scroll (respects
  `prefers-reduced-motion`), accessible focus states and Esc-to-close.
- Fully responsive 320px → 1440px+, lazy-loaded images (hero excluded).
- SEO: unique title/meta per page, canonical + Open Graph, LocalBusiness,
  BreadcrumbList and Product JSON-LD, descriptive alt text.

## Deploy

Any static host works — upload the whole folder:

- **GitHub Pages:** push the folder to a repo, enable Pages. All links/assets
  use relative paths, so project subpaths (`username.github.io/repo/`) work.
- **Netlify / Vercel / Cloudflare Pages:** drag-and-drop or connect the repo;
  no build command needed (or set it to `python3 build.py`).
- **Shared hosting:** upload via FTP to `public_html`.

Before launch: set `base_url` to the real domain, rebuild, and submit
`sitemap.xml` in Google Search Console.

## Project structure

```
config/site.config.json   business identity, colours, contact, base URL
config/catalog.json       categories, products, brands, services, FAQs, gallery
build.py                  regenerates the entire site from config
assets/css/styles.css     design system
assets/js/main.js         search, filters, forms, gallery, FAQ, lightbox
assets/js/catalog-data.js generated search data (do not edit)
assets/images/            photography (+ SOURCES.md)
<route>/index.html        generated pages (do not edit)
```
