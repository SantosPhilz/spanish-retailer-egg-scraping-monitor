"""
Spanish Retailer Egg Scraping Monitor

Purpose:
    Prototype quarterly scraper for online egg product listings across five Spanish retailers.
    The workflow extracts product-level listing data where available and classifies egg
    production systems into cage-free or non-cage categories.

Important:
    Retailer websites change often. This script is a public-safe prototype and may need
    selector updates before each quarterly run.

Suggested use:
    python scripts/egg_scraper_monitor.py

Dependencies:
    pip install playwright beautifulsoup4 pandas
    playwright install
"""

from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
from datetime import date
from pathlib import Path
import csv
import json
import re
import time


SCRAPE_DATE = date.today().isoformat()
OUTDIR = Path(f"outputs/egg_scrape_{SCRAPE_DATE}")
OUTDIR.mkdir(parents=True, exist_ok=True)

POSTCODE = "28013"
HEADLESS = True

TARGETS = [
    {
        "retailer": "Carrefour",
        "url": "https://www.carrefour.es/supermercado/la-despensa/huevos/huevos-frescos/cat20178/c",
        "method": "carrefour_impressions",
    },
    {
        "retailer": "DIA",
        "url": "https://www.dia.es/huevos-leche-y-mantequilla/huevos/c/L2055",
        "method": "json_ld_itemlist",
    },
    {
        "retailer": "Eroski",
        "url": "https://supermercado.eroski.es/es/supermercado/2059698-frescos/2059760-huevos/",
        "method": "generic_page_text",
    },
    {
        "retailer": "Mercadona",
        "url": "https://tienda.mercadona.es/categories/79",
        "method": "mercadona_postcode_then_text",
    },
    {
        "retailer": "Lidl",
        "url": "https://www.lidl.es/",
        "method": "lidl_search_or_policy",
    },
]


def clean_text(text):
    return re.sub(r"\s+", " ", str(text)).strip()


def classify_production(text):
    """Classify egg production system from product title or page text."""
    if not text:
        return "unknown", "unknown", "unknown"

    t = text.lower()

    if re.search(r"ecol[oó]gic|organic|bio\b|org[aá]nic", t):
        return "0", "organic/ecológico", "yes"

    if re.search(r"camper|free[- ]?range|aire libre", t):
        return "1", "free-range/campero", "yes"

    if re.search(
        r"\bsuelo\b|raised on the ground|hens raised on the ground|floor|barn|"
        r"gallinas criadas en suelo|gallinas criadas en el suelo|criados en suelo",
        t,
    ):
        return "2", "barn/suelo", "yes"

    if re.search(r"jaula|enjaulad|jaulas acondicionadas|caged|cage", t):
        return "3", "caged/jaula", "no"

    return "unknown", "unknown", "unknown"


def detect_product_type(product_name):
    t = product_name.lower()

    if "codorniz" in t or "quail" in t:
        return "quail_eggs_exclude_or_separate"

    if "claras" in t or "pasteurizadas" in t or "ovoproducto" in t or "huevo líquido" in t:
        return "egg_ingredient_or_processed_egg"

    if "huevo" in t or "huevos" in t:
        return "hen_shell_eggs"

    return "other_or_unknown"


def add_row(
    rows,
    retailer,
    product_name,
    price="",
    availability="",
    brand="",
    item_id="",
    ean="",
    product_url="",
    source_type="",
    source_url="",
):
    product_name = clean_text(product_name)
    if not product_name:
        return

    code, system, cage_free = classify_production(product_name)
    product_type = detect_product_type(product_name)

    rows.append(
        {
            "scrape_date": SCRAPE_DATE,
            "retailer": retailer,
            "product_name": product_name,
            "brand": brand,
            "price_eur": price,
            "availability": availability,
            "item_id": item_id,
            "ean": ean,
            "product_url": product_url,
            "production_code": code,
            "production_system": system,
            "cage_free": cage_free,
            "product_type": product_type,
            "source_type": source_type,
            "source_url": source_url,
        }
    )


def accept_cookies(page):
    for text in [
        "Aceptar todas",
        "Aceptar todo",
        "Aceptar",
        "Acepto",
        "I Accept",
        "Accept all",
        "Accept",
        "Rechazar todas",
        "Rechazar",
    ]:
        try:
            page.get_by_text(text, exact=False).click(timeout=2500)
            time.sleep(1)
            return True
        except Exception:
            pass
    return False


def extract_carrefour_products(html, rows, retailer, source_url):
    match = re.search(r'window\["impressions"\]\s*=\s*(\[.*?\]);', html, flags=re.DOTALL)
    if not match:
        return 0

    try:
        products = json.loads(match.group(1))
    except Exception:
        return 0

    before = len(rows)
    for p in products:
        product_name = clean_text(p.get("item_name", "").replace("-", " "))
        add_row(
            rows=rows,
            retailer=retailer,
            product_name=product_name,
            price=p.get("price", ""),
            availability="listed",
            brand=clean_text(p.get("item_brand", "")),
            item_id=clean_text(p.get("item_id", "")),
            ean=clean_text(p.get("item_ean", "")),
            source_type="window_impressions",
            source_url=source_url,
        )
    return len(rows) - before


def extract_json_ld_itemlist(html, rows, retailer, source_url):
    soup = BeautifulSoup(html, "html.parser")
    scripts = soup.find_all("script", type="application/ld+json")

    before = len(rows)
    for script in scripts:
        raw = script.string or script.get_text()
        if not raw:
            continue

        try:
            data = json.loads(raw.strip())
        except Exception:
            continue

        data_blocks = data if isinstance(data, list) else [data]
        for block in data_blocks:
            if not isinstance(block, dict) or block.get("@type") != "ItemList":
                continue

            for entry in block.get("itemListElement", []):
                item = entry.get("item", {})
                offers = item.get("offers", {})
                product_name = clean_text(item.get("name", ""))
                price = offers.get("price", "")
                availability_url = clean_text(offers.get("availability", ""))
                product_url = clean_text(entry.get("url", ""))

                if "InStock" in availability_url:
                    availability = "in_stock"
                elif "OutOfStock" in availability_url:
                    availability = "out_of_stock"
                else:
                    availability = "unknown"

                add_row(
                    rows=rows,
                    retailer=retailer,
                    product_name=product_name,
                    price=price,
                    availability=availability,
                    brand=f"{retailer} or listed brand",
                    product_url=product_url,
                    source_type="json_ld_itemlist",
                    source_url=source_url,
                )

    return len(rows) - before


def extract_generic_egg_text(html, rows, retailer, source_url):
    soup = BeautifulSoup(html, "html.parser")
    candidates = []

    for tag in soup.find_all(["h1", "h2", "h3", "h4", "a", "span", "p", "div", "img"]):
        text = tag.get("alt", "") if tag.name == "img" else tag.get_text(" ", strip=True)
        text = clean_text(text)

        if re.search(r"huevo|huevos|camper|ecol[oó]gic|suelo|jaula|codorniz", text, flags=re.IGNORECASE):
            candidates.append(text)

    before = len(rows)
    seen = set()
    for c in candidates:
        c = clean_text(c)
        if len(c) < 8 or len(c) > 220:
            continue

        key = c.lower()
        if key in seen:
            continue
        seen.add(key)

        if any(bad in key for bad in ["receta", "cookies", "privacidad", "newsletter", "iniciar sesión"]):
            continue

        add_row(
            rows=rows,
            retailer=retailer,
            product_name=c,
            source_type="generic_text_or_alt",
            source_url=source_url,
        )

    return len(rows) - before


def run_scrape():
    all_rows = []
    log_rows = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=HEADLESS)
        context = browser.new_context(
            viewport={"width": 1366, "height": 768},
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
        )

        page = context.new_page()

        for target in TARGETS:
            retailer = target["retailer"]
            url = target["url"]
            method = target["method"]
            status = "unknown"
            error_message = ""
            extracted_count = 0

            try:
                page.goto(url, wait_until="domcontentloaded", timeout=60000)
                time.sleep(6)
                accept_cookies(page)

                html = page.content()

                if method == "carrefour_impressions":
                    extracted_count = extract_carrefour_products(html, all_rows, retailer, url)
                elif method == "json_ld_itemlist":
                    extracted_count = extract_json_ld_itemlist(html, all_rows, retailer, url)

                if extracted_count == 0:
                    extracted_count = extract_generic_egg_text(html, all_rows, retailer, url)

                status = "loaded_and_extracted" if extracted_count > 0 else "loaded_but_no_products_extracted"

            except Exception as e:
                status = "failed"
                error_message = str(e)

            log_rows.append(
                {
                    "scrape_date": SCRAPE_DATE,
                    "retailer": retailer,
                    "url": url,
                    "method": method,
                    "status": status,
                    "extracted_count": extracted_count,
                    "error_message": error_message,
                }
            )

        browser.close()

    product_csv = OUTDIR / "egg_listing_classification.csv"
    fieldnames = [
        "scrape_date",
        "retailer",
        "product_name",
        "brand",
        "price_eur",
        "availability",
        "item_id",
        "ean",
        "product_url",
        "production_code",
        "production_system",
        "cage_free",
        "product_type",
        "source_type",
        "source_url",
    ]

    with product_csv.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(all_rows)

    log_csv = OUTDIR / "scrape_log.csv"
    with log_csv.open("w", newline="", encoding="utf-8") as f:
        log_fields = ["scrape_date", "retailer", "url", "method", "status", "extracted_count", "error_message"]
        writer = csv.DictWriter(f, fieldnames=log_fields)
        writer.writeheader()
        writer.writerows(log_rows)

    print(f"Saved product-level CSV: {product_csv}")
    print(f"Saved scrape log: {log_csv}")


if __name__ == "__main__":
    run_scrape()
