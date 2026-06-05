# PDF to Markdown

Converts a folder of PDFs to Markdown files using the [Marker API](https://www.datalab.to).

Drop your PDFs in the input folder, run the script, and find the converted `.md` files in the output folder. That's it.

## Setup

1. Copy `.env.example` to `.env` and fill in your values:

```
API_KEY=your_api_key_here
API_URL=https://www.datalab.to/api/v1/marker
PDF_DIR=C:\path\to\your\pdfs
OUTPUT_DIR=C:\path\to\output
POLL_INTERVAL=5
```

2. Install dependencies:

```
pip install requests
```

3. Run:

```
python convert_papers.py
```

## How it works

The script submits each PDF to the Marker API, polls until conversion is done, then saves the result as a `.md` file with the same name alongside your PDFs.
