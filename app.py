import os
from typing import Literal

from fastapi import Depends, FastAPI, Header, HTTPException, Response
from pydantic import BaseModel, Field
from weasyprint import HTML

API_KEY = os.environ.get("WEASYPRINT_API_KEY", "")
PAGE_SIZES = {"A4", "A5", "LETTER", "LEGAL", "B5"}

app = FastAPI(
    title="Universal Publishing · PDF service",
    version="1.0.0",
    description="Stateless PDF renderer with full Unicode and RTL support.",
)


class RenderRequest(BaseModel):
    html: str = Field(min_length=1, description="Full HTML document to render")
    page_size: Literal["A4", "A5", "LETTER", "LEGAL", "B5"] = "A5"
    margin_mm: int = Field(default=20, ge=0, le=60)
    base_url: str | None = Field(
        default=None,
        description="Base URL used to resolve relative asset paths.",
    )
    metadata: dict | None = None


def authorize(authorization: str | None = Header(default=None)) -> None:
    if not API_KEY:
        return
    if not authorization:
        raise HTTPException(status_code=401, detail="Missing Authorization header.")
    if authorization != f"Bearer {API_KEY}":
        raise HTTPException(status_code=401, detail="Invalid service key.")


@app.get("/health")
def health() -> dict:
    return {"ok": True, "engine": "weasyprint", "version": "1.0.0"}


@app.get("/")
def root() -> dict:
    return {"service": "Universal Publishing PDF", "docs": "/docs", "health": "/health"}


@app.post("/render", dependencies=[Depends(authorize)])
def render(payload: RenderRequest) -> Response:
    if payload.page_size.upper() not in PAGE_SIZES:
        raise HTTPException(status_code=422, detail="Unsupported page size.")

    margin = payload.margin_mm
    page_rule = f"@page {{ size: {payload.page_size}; margin: {margin}mm; }}"

    if "<style>" in payload.html:
        html = payload.html.replace("<style>", f"<style>{page_rule}\n", 1)
    else:
        html = f"<style>{page_rule}</style>\n{payload.html}"

    try:
        document = HTML(string=html, base_url=payload.base_url).render()
        pdf = document.write_pdf()
    except Exception as exc:
        raise HTTPException(status_code=422, detail=f"Render failed: {exc}") from exc

    if not pdf:
        raise HTTPException(status_code=500, detail="WeasyPrint returned an empty document.")

    return Response(
        content=pdf,
        media_type="application/pdf",
        headers={
            "x-page-count": str(len(document.pages)),
            "x-engine": "weasyprint",
            "content-disposition": 'inline; filename="document.pdf"',
            "cache-control": "no-store",
        },
    )