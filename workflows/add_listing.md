# Workflow — Add or update a property listing

**Objective:** Put a new property on the website (or update an existing one),
end to end.

## Inputs required
- The property proposal (PDF is ideal — it has price, specs, features, location)
- Photos (either inside the PDF or as separate image files)

## Steps

1. **Pick a slug** — a short, url-safe id, lowercase with hyphens.
   e.g. `casa-solis`, `villa-marigold`, `dona-paula-heights`.

2. **Add the photos** to `assets/properties/<slug>/` with these stems
   (only the ones you have; the gallery adapts):
   - `exterior.jpg` — used on the listing-grid card
   - `pool.jpg` — the big hero image on the detail page
   - `living.jpg`, `dining.jpg`, `primary.jpg`, `bedroom.jpg`,
     `kitchen.jpg`, `bath.jpg`, `aerial.jpg`, `location.jpg` — gallery
   Keep each **1400–1900px wide, `.jpg`, under ~500 KB**. Optimise big files:
   ```
   python3 tools/optimize_images.py assets/properties/<slug>
   ```
   (see `tools/optimize_images.py`; run only if photos are large.)

3. **Add a listing object** to the `listings` array in `data/listings.json`.
   Copy the `casa-solis` block and edit every field. Key fields:
   - `slug` — must match the folder name in step 2
   - `featured` — set `true` on the ONE listing you want on the home page
     (set the previous featured listing to `false`)
   - `price_value` — the price in **rupees as a plain number** (₹6.5 Cr =
     `65000000`). This drives the price filter — get it right.
   - `beds_value` — highest bedroom count as a number (drives the beds filter)
   - `area_value` — built-up sq ft as a number
   - `location` — the area name (e.g. `Siolim`); becomes a filter option
   - `category` — `villa`, `apartment` or `plot`. **Required.** This is what
     puts the listing on the right category page and in the Properties
     dropdown; get it wrong and the home shows up under the wrong menu item.
     Villaments count as `villa`; studios and flats as `apartment`.
   - `region` — `North Goa` or `South Goa`, which drives the two region
     category pages. Spelling must match exactly.
   - `hero_image` / `card_image` / `gallery[].img` — the photo **stems** from
     step 2 (no `.jpg`, no path)

4. **Rebuild the site:**
   ```
   python3 tools/build_site.py
   ```
   It regenerates `index.html`, `properties/index.html`, and one
   `properties/<slug>/index.html` per listing.

5. **Preview** (see `workflows/build_site.md`) and confirm the new card appears,
   filters work, and the detail page looks right.

## Rental listings

The site also has a **Rentals** section (`/rentals/`), generated the same way from
the `rentals` array in `data/listings.json`. To add a rental home:

1. Same as a sale listing: pick a slug, put photos in `assets/properties/<slug>/`
   (slugs must be unique across `listings` **and** `rentals` — the build fails on
   duplicates).
2. Add the listing object to the `rentals` array instead of `listings`.
   Same fields as a sale listing, plus / adjusted:
   - `status` — `"For Rent"`
   - `term` — `"Monthly"` (long stays) or `"Nightly"` (holiday lets); drives the
     Stay filter on the rentals grid
   - `price_display` / `price_note` — **rents are always shown** (unlike sale
     listings, which stay "Price on Request"): e.g. `"₹2.5 L"` +
     `"per month + maintenance"`, or `"₹25,000"` + `"per night"`
   - `price_value` — the rent as a number (used only for future filtering)
   - `brokerage_display` (optional) — overrides the site-wide sale brokerage line,
     e.g. `"One month's rent + GST"`
   - `rental` (investment-case block) is ignored on rental pages — omit it.
3. Rebuild with `python3 tools/build_site.py` — it writes `rentals/index.html`
   and `rentals/<slug>/index.html`, and adds both to the sitemap.

With zero rentals the grid page still builds, showing an enquiry-led
"being curated" state — so the nav link is always safe.

## Category pages & the Properties dropdown

The `collections` array in `data/listings.json` drives three things at once: a
landing page at `/properties/<slug>/`, an entry in the **Properties** nav
dropdown, and a link in the footer. You do not wire any of those up by hand.

Each collection picks its listings one of two ways:

- `include_rule` — a field match, e.g. `{"category": "villa"}` or
  `{"region": "South Goa"}`. **Prefer this.** A new listing joins the right
  category pages automatically the moment you set its `category` and `region`.
- `include_slugs` — an explicit list, for a hand-picked set. Both can be used
  together; a listing matching either one appears.

Other fields on a collection: `nav_label` (the short menu text), `eyebrow`,
`h1`, `lede`, `seo_title`, `seo_description`, and optional `body` blocks and
`faqs` for the long-form SEO copy below the grid. Set `"in_nav": false` to
build the page but keep it out of the menu and footer.

Nav and footer order follows the array order, so reorder the array to reorder
the menu. The build **fails** if a collection matches no listings — an empty
category page is worse than none.

## Notes & gotchas
- The generator is deterministic — safe to re-run any time. It only writes HTML;
  it never touches your photos or data.
- `services/index.html` is **not generated** — it is hand-maintained. If you
  change the nav or footer in `build_site.py`, update that one file by hand to
  match, or its menu will silently drift out of sync.
- Changing `assets/css/site.css` or `assets/js/site.js`? Bump `ASSET_VER` in
  `tools/build_site.py` so browsers fetch the new file instead of a cached one.
- To **remove** a listing: delete its object from `listings.json` (and optionally
  its photo folder), then rebuild.
- If a listing has fewer photos, just shorten its `gallery` array — the layout
  reflows. The first `wide` image spans two columns.
