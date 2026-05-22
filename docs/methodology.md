# Methodology

## Objective
The project sets up a quarterly monitoring method for online egg listings across five Spanish retailers: Mercadona, Carrefour, Lidl, Eroski, and DIA.

The aim is to check whether online shell-egg listings align with public cage-free commitments and to flag listings that need product-page, pack-image, or supplier validation.

## Production system classification
The classification follows the common EU/Spanish egg coding logic:

| Code/text | Production system | Cage-free status |
|---|---|---|
| 0 / ecológico / organic | Organic | Cage-free |
| 1 / campero / free-range | Free-range | Cage-free |
| 2 / suelo / barn / floor-raised | Barn or floor-raised | Cage-free |
| 3 / jaula / jaulas acondicionadas | Caged or enriched cage | Not cage-free |
| Not stated | Unclear | Unknown / needs validation |

## Technical approach
The scraper uses retailer-specific extraction routes because supermarket websites expose data differently.

- Carrefour: product information can be extracted from `window["impressions"]`.
- DIA: product information can be extracted from JSON-LD `ItemList`.
- Eroski: a product-card-specific extraction method is needed to avoid duplicate page text.
- Mercadona: API/category routes may return listings, but postcode/session handling is important.
- Lidl: public policy/manual validation may be more reliable unless a stable fresh-egg category URL is identified.

## Quarterly monitoring recommendation
Run the scrape in the first week of January, April, July, and October.

For each run, save:
- cleaned CSV
- scrape log
- raw HTML
- screenshots
- product-page validation notes
- summary table
