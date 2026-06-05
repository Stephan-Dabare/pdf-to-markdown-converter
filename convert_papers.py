import time
import requests
from pathlib import Path

API_KEY = ""
API_URL = ""
PDF_DIR = Path("pdfs")
OUTPUT_DIR = Path("output")
POLL_INTERVAL = 5

env_path = Path(".env")
if env_path.exists():
    print("Loading configuration from .env file...")
    with env_path.open() as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" in line:
                key, value = line.split("=", 1)
                key, value = key.strip(), value.strip()
                # strip surrounding quotes
                if len(value) >= 2 and value[0] == value[-1] and value[0] in ('"', "'"):
                    value = value[1:-1]
                if key == "API_KEY":
                    API_KEY = value
                elif key == "API_URL":
                    API_URL = value
                elif key == "PDF_DIR":
                    PDF_DIR = Path(value)
                elif key == "OUTPUT_DIR":
                    OUTPUT_DIR = Path(value)
                elif key == "POLL_INTERVAL":
                    POLL_INTERVAL = int(value)

headers = {"X-Api-Key": API_KEY}

def submit_pdf(pdf_path: Path) -> str | None:
    print(f"\n[{pdf_path.name}] Submitting...")
    with open(pdf_path, "rb") as f:
        response = requests.post(
            API_URL,
            headers=headers,
            files={"file": (pdf_path.name, f, "application/pdf")},
            data={
                "langs": "English",
                "force_ocr": "false",
                "output_format": "markdown",
                "use_llm": "false",
                "disable_image_extraction": "false",
            },
        )
    if not response.ok:
        print(f"[{pdf_path.name}] Submission failed: {response.status_code} {response.text}")
        return None
    data = response.json()
    check_url = data.get("request_check_url")
    if not check_url:
        print(f"[{pdf_path.name}] No request_check_url in response: {data}")
        return None
    print(f"[{pdf_path.name}] Submitted. Polling: {check_url}")
    return check_url

def poll_until_complete(pdf_name: str, check_url: str) -> str | None:
    while True:
        time.sleep(POLL_INTERVAL)
        resp = requests.get(check_url, headers=headers)
        if not resp.ok:
            print(f"[{pdf_name}] Poll error: {resp.status_code} {resp.text}")
            return None
        data = resp.json()
        status = data.get("status", "unknown")
        print(f"[{pdf_name}] Status: {status}")
        if status == "complete":
            return data.get("markdown") or data.get("output") or ""
        if status in ("failed", "error"):
            print(f"[{pdf_name}] Conversion failed: {data}")
            return None

def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    pdfs = sorted(PDF_DIR.glob("*.pdf"))
    if not pdfs:
        print(f"No PDF files found in {PDF_DIR}")
        return

    print(f"Found {len(pdfs)} PDF(s) to convert.")

    for pdf in pdfs:
        check_url = submit_pdf(pdf)
        if check_url is None:
            continue

        markdown = poll_until_complete(pdf.name, check_url)
        if markdown is None:
            print(f"[{pdf.name}] Failed — skipping.")
            continue

        out_path = OUTPUT_DIR / (pdf.stem + ".md")
        out_path.write_text(markdown, encoding="utf-8")
        print(f"[{pdf.name}] Done -> {out_path}")

    print("\nAll done.")

if __name__ == "__main__":
    main()
