import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse


def load_google_doc(doc_url: str) -> str:
    # 1️⃣ Validate URL
    if "docs.google.com/document" not in doc_url:
        raise ValueError("Invalid Google Doc URL. Please provide a document link.")

    # 2️⃣ Convert any Google Doc URL → exportable HTML URL
    if "/edit" in doc_url:
        export_url = doc_url.split("/edit")[0] + "/export?format=html"
    else:
        export_url = doc_url.rstrip("/") + "/export?format=html"

    # 3️⃣ Add headers (IMPORTANT – prevents Google blocking)
    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    response = requests.get(export_url, headers=headers, timeout=10)

    # 4️⃣ Handle access issues
    if response.status_code == 403:
        raise PermissionError(
            "Google Doc is private. Please set sharing to 'Anyone with the link → Viewer'."
        )

    if response.status_code != 200:
        raise RuntimeError(
            f"Failed to fetch document. HTTP Status: {response.status_code}"
        )

    # 5️⃣ Parse HTML safely
    soup = BeautifulSoup(response.text, "html.parser")

    # Remove scripts/styles
    for tag in soup(["script", "style"]):
        tag.decompose()

    text = soup.get_text(separator="\n")
    text = "\n".join(line.strip() for line in text.splitlines() if line.strip())

    # 6️⃣ Empty document check
    if not text:
        raise ValueError("Google Doc is empty or contains no readable text.")

    return text
