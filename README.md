# Spanish Retailer Egg Scraping Monitor

## Overview
This repository presents a public-safe Python workflow for monitoring online egg product listings across five Spanish retailers. The project was prepared for a client-facing data analysis task and has been adapted here as a professional portfolio project.

The workflow focuses on:
- scraping public product listing pages,
- extracting product names, prices, availability, and source information,
- classifying shell-egg production systems,
- separating hen shell eggs from quail eggs and processed egg products,
- summarizing cage-free, caged, and unknown listings,
- and setting up a repeatable quarterly monitoring approach.

## Retailers covered
- Mercadona
- Carrefour
- Lidl
- Eroski
- DIA

## Why this project matters
Retailers often publish cage-free commitments, but product-level online listings can provide a useful check of what consumers can actually see and buy. This project creates a light monitoring workflow that can be repeated quarterly to identify:
- cage-free listings,
- caged listings,
- unclear listings needing validation,
- and gaps between public commitments and online product evidence.

## Methods used
- Python web scraping
- Playwright browser automation
- BeautifulSoup HTML parsing
- JSON and JSON-LD extraction
- rule-based text classification
- CSV output generation
- product-level data cleaning and summarization

## Production system classification
The classification logic maps product title or page text to production systems:

| Code/text | Production system | Cage-free status |
|---|---|---|
| 0 / organic / ecológico | Organic | Cage-free |
| 1 / campero / free-range | Free-range | Cage-free |
| 2 / suelo / barn / floor-raised | Barn or floor-raised | Cage-free |
| 3 / jaula / jaulas acondicionadas | Caged or enriched cage | Not cage-free |
| Not stated | Unclear | Unknown / needs validation |

## Repository structure
- `scripts/egg_scraper_monitor.py` – prototype Python scraper
- `scripts/analyze_listing_classification.py` – simple summary analysis script
- `data/sample_egg_listing_classification.csv` – public-safe sample classification output
- `outputs/listing_summary_by_retailer.csv` – summary output
- `docs/methodology.md` – methodology note
- `requirements.txt` – Python package requirements

## Key portfolio skills shown
- Python programming
- web scraping
- data collection
- data cleaning
- rule-based classification
- data validation
- CSV output generation
- client-style analytical reporting
- repeatable monitoring workflow design

## Important note
This is a public-safe portfolio version. It does not mention the original client name and does not include private working notes. The project is presented as a client-facing data analysis and scraping workflow using public website information.

## Suggested portfolio title
**Spanish Retailer Egg Scraping and Cage-Free Classification Monitor**

## Suggested GitHub description
Python workflow for quarterly scraping and classification of online egg listings across Spanish retailers.

## Contact
- GitHub: https://github.com/SantosPhilz
- LinkedIn: https://www.linkedin.com/in/philip-b-d-ajayi
- Email: ajayiphilip70@gmail.com
