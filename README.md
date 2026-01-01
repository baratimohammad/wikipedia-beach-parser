# Wikipedia Beach Parser

Scrape a Wikipedia beach category page, collect each beach's page URL, and pull longitude/latitude coordinates into a CSV. The workflow lives in `Playground.ipynb`.

## Setup
- Python 3.10+ with `venv` available.
- An email address for the `User-Agent` header (required by Wikimedia scraping policy).

Create a `.env` so `load_dotenv()` in the notebook can read the configuration:

```bash
cat > .env <<'EOF'
EMAIL=you@example.com                    # required
WIKIPEDIA_URL=https://en.wikipedia.org/wiki/Category:Beaches_of_New_South_Wales
EOF
```

Install dependencies and export the environment before opening the notebook:

```bash
python3 -m venv .venv && \
source .venv/bin/activate && \
pip install -r requirements.txt && \
export $(grep -v '^#' .env | xargs) && \
jupyter notebook Playground.ipynb
```

To run the standalone script instead of the notebook:

```bash
python3 -m venv .venv && \
source .venv/bin/activate && \
pip install -r requirements.txt && \
export $(grep -v '^#' .env | xargs) && \
python extract/assets/extract_beaches.py
```

## Notebook guide
- **Configure**: First cell loads `.env` and prints `WIKIPEDIA_URL` and `EMAIL`.
- **Fetch**: `get_wikipedia_page` pulls HTML with a custom `User-Agent`.
- **Parse**: `get_beach_urls` builds a map of beach name → Wikipedia URL.
- **Coordinates**: `batch_beach_coordinates` walks each page, extracts `geo-dec` coords, and sleeps briefly between requests.
- **Output**: Valid results are written to `beach_coordinates.csv` (sample data in `batch_coordinates.csv`).

Run the notebook top-to-bottom to regenerate the CSV for any category URL you provide.
