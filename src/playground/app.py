"""FastAPI application: routes, templates and per-demo static mounts.

This module is the *only* place that knows about HTTP. It is also entirely
demo-agnostic - every route below is generic, driven by the registry and by
what each demo declares about itself.
"""

from __future__ import annotations

import logging

from fastapi import FastAPI, HTTPException, Request, WebSocket
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from playground import __version__
from playground.config import STATIC_DIR, TEMPLATE_DIR, settings
from playground.core.demo import Demo
from playground.registry import registry
from playground.web import documents, equations
from playground.web.stream import run_demo_stream

log = logging.getLogger(__name__)

templates = Jinja2Templates(directory=str(TEMPLATE_DIR))
templates.env.globals["version"] = __version__
# Demo metadata is written in Markdown too, so a tagline can carry an equation.
templates.env.filters["md"] = documents.render_text
templates.env.filters["md_inline"] = documents.render_inline

CONTENT_DIR = TEMPLATE_DIR.parent / "content"


def create_app() -> FastAPI:
    app = FastAPI(
        title="Physics Playground",
        version=__version__,
        docs_url="/api/docs",
        redoc_url=None,
    )

    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

    # Each demo's own JS/CSS is served from its own package directory, so a
    # demo stays a single self-contained folder: physics, prose and drawing
    # code together.
    for demo in registry():
        if demo.static_dir is not None:
            app.mount(
                f"/demos/{demo.slug}/static",
                StaticFiles(directory=str(demo.static_dir)),
                name=f"static-{demo.slug}",
            )

    _register_routes(app)
    return app


def _split_topics(raw: str) -> list[str]:
    """Parse the ``?topics=a,b`` the drawer sends from a demo page."""
    return [topic.strip() for topic in raw.split(",") if topic.strip()]


def _require_demo(slug: str) -> Demo:
    demo = registry().get(slug)
    if demo is None:
        raise HTTPException(status_code=404, detail=f"No demo called {slug!r}.")
    return demo


def _register_routes(app: FastAPI) -> None:
    @app.get("/healthz", include_in_schema=False)
    async def healthz() -> JSONResponse:
        return JSONResponse({"status": "ok", "demos": len(registry())})

    @app.get("/", response_class=HTMLResponse)
    async def index(request: Request) -> HTMLResponse:
        return templates.TemplateResponse(
            request,
            "index.html",
            {
                "ready": registry().ready(),
                "planned": registry().planned(),
                "intro": documents.load(CONTENT_DIR / "index.md"),
            },
        )

    @app.get("/about", response_class=HTMLResponse)
    async def about(request: Request) -> HTMLResponse:
        return templates.TemplateResponse(
            request,
            "page.html",
            {
                "document": documents.load(CONTENT_DIR / "about.md"),
                "page_title": "How this works",
            },
        )

    @app.get("/api/demos")
    async def api_demos() -> JSONResponse:
        return JSONResponse([demo.as_dict() for demo in registry()])

    @app.get("/equations", response_class=HTMLResponse)
    async def equation_sheet(request: Request, topics: str = "") -> HTMLResponse:
        """The whole sheet as a page, for reading or printing."""
        return templates.TemplateResponse(
            request,
            "equations.html",
            {
                "sections": equations.for_topics(_split_topics(topics)),
                "hide_equation_sheet": True,
            },
        )

    @app.get("/api/equations", response_class=HTMLResponse)
    async def equation_sheet_fragment(request: Request, topics: str = "") -> HTMLResponse:
        """The sheet as an HTML fragment for the drawer.

        Rendered on the server, marked up for the demo's topics, so the client
        side of the drawer stays a hundred lines of plumbing with no physics and
        no equations in it.
        """
        return templates.TemplateResponse(
            request,
            "_equation_sheet.html",
            {"sections": equations.for_topics(_split_topics(topics))},
        )

    @app.get("/demos/{slug}", response_class=HTMLResponse)
    async def demo_page(request: Request, slug: str) -> HTMLResponse:
        demo = _require_demo(slug)
        explanation = documents.load_optional(demo.explanation_path)
        template = "demo.html" if demo.status == "ready" else "planned.html"
        return templates.TemplateResponse(
            request,
            template,
            {
                "demo": demo,
                "spec": demo.as_dict(),
                "explanation": explanation,
                "has_notes": demo.notes_path is not None,
            },
        )

    @app.get("/demos/{slug}/notes", response_class=HTMLResponse)
    async def demo_notes(request: Request, slug: str) -> HTMLResponse:
        demo = _require_demo(slug)
        notes = documents.load_optional(demo.notes_path)
        if notes is None:
            raise HTTPException(status_code=404, detail="This demo has no notes.")
        return templates.TemplateResponse(
            request,
            "notes.html",
            {"demo": demo, "document": notes},
        )

    @app.websocket("/ws/demos/{slug}")
    async def demo_socket(websocket: WebSocket, slug: str) -> None:
        demo = registry().get(slug)
        if demo is None:
            await websocket.close(code=1008, reason="Unknown demo.")
            return
        await run_demo_stream(websocket, demo, settings)

    @app.exception_handler(404)
    async def not_found(request: Request, exc: HTTPException) -> HTMLResponse:
        return templates.TemplateResponse(
            request,
            "error.html",
            {"code": 404, "message": exc.detail or "Not found."},
            status_code=404,
        )


app = create_app()
