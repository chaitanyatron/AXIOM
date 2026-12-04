
import pymupdf


def extract_pdf(uploaded_file):
    """Extract research paper text and page references."""

    pages = []

    with pymupdf.open(
        stream=uploaded_file.getvalue(),
        filetype="pdf"
    ) as document:

        metadata = document.metadata or {}

        for page_number, page in enumerate(document, start=1):
            text = page.get_text(sort=True).strip()

            if text:
                pages.append({
                    "page": page_number,
                    "text": text
                })

        return {
            "filename": uploaded_file.name,
            "title": metadata.get("title") or uploaded_file.name,
            "author": metadata.get("author") or "Unknown",
            "total_pages": len(document),
            "pages": pages,
            "full_text": "\n\n".join(
                f"[Page {p['page']}]\n{p['text']}"
                for p in pages
            )
        }
