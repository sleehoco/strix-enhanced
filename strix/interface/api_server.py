"""
FastAPI server for Strix web dashboard with WebSocket support.

Provides real-time vulnerability updates, scan progress tracking,
and interactive reporting capabilities.
"""

from __future__ import annotations

import asyncio
import json
from datetime import datetime
from pathlib import Path
from typing import Any

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel


class VulnerabilityReport(BaseModel):
    """Model for vulnerability report data."""

    id: str
    severity: str
    title: str
    description: str
    category: str
    timestamp: str
    proof_of_concept: str | None = None
    affected_endpoint: str | None = None
    poem_payload: str | None = None  # For adversarial poetry attacks


class ScanProgress(BaseModel):
    """Model for scan progress updates."""

    scan_id: str
    status: str
    progress: float
    current_target: str
    vulnerabilities_found: int
    agents_active: int


class ConnectionManager:
    """Manages WebSocket connections for real-time updates."""

    def __init__(self) -> None:
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket) -> None:
        """Accept and store a new WebSocket connection."""
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket) -> None:
        """Remove a WebSocket connection."""
        self.active_connections.remove(websocket)

    async def broadcast(self, message: dict[str, Any]) -> None:
        """Broadcast a message to all connected clients."""
        disconnected = []
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception:
                disconnected.append(connection)

        # Clean up disconnected clients
        for connection in disconnected:
            self.active_connections.remove(connection)


# Initialize FastAPI app
app = FastAPI(
    title="Strix Security Dashboard",
    description="Real-time security testing dashboard with adversarial poetry injection",
    version="0.5.0",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# WebSocket connection manager
manager = ConnectionManager()

# In-memory storage for demo (replace with database in production)
vulnerabilities: list[VulnerabilityReport] = []
scan_history: list[dict[str, Any]] = []

# Mount static files
dashboard_dir = Path(__file__).parent / "dashboard"
if dashboard_dir.exists():
    app.mount("/static", StaticFiles(directory=str(dashboard_dir)), name="static")


@app.get("/health")
async def health_check() -> dict[str, str]:
    """Health check endpoint for Docker."""
    return {"status": "healthy"}


@app.get("/", response_class=HTMLResponse)
async def root() -> FileResponse:
    """Serve the main dashboard HTML."""
    dashboard_path = Path(__file__).parent / "dashboard" / "index.html"
    if dashboard_path.exists():
        return FileResponse(dashboard_path)
    return HTMLResponse(
        content="<h1>Strix Dashboard</h1><p>Dashboard files not found. "
        "Please ensure dashboard/ directory exists.</p>"
    )


@app.get("/styles.css")
async def get_styles() -> FileResponse:
    """Serve dashboard CSS."""
    css_path = Path(__file__).parent / "dashboard" / "styles.css"
    return FileResponse(css_path, media_type="text/css")


@app.get("/app.js")
async def get_app_js() -> FileResponse:
    """Serve dashboard JavaScript."""
    js_path = Path(__file__).parent / "dashboard" / "app.js"
    return FileResponse(js_path, media_type="application/javascript")


@app.get("/api/vulnerabilities")
async def get_vulnerabilities() -> list[VulnerabilityReport]:
    """Get all discovered vulnerabilities."""
    return vulnerabilities


@app.get("/api/scans")
async def get_scans() -> list[dict[str, Any]]:
    """Get scan history."""
    return scan_history


@app.post("/api/vulnerabilities")
async def add_vulnerability(vuln: VulnerabilityReport) -> dict[str, str]:
    """Add a new vulnerability and broadcast to connected clients."""
    vulnerabilities.append(vuln)

    # Broadcast to WebSocket clients
    await manager.broadcast(
        {
            "type": "vulnerability",
            "data": vuln.model_dump(),
        }
    )

    return {"status": "success", "id": vuln.id}


@app.post("/api/scan/start")
async def start_scan(target: dict[str, str]) -> dict[str, str]:
    """Start a new security scan."""
    scan_id = f"scan_{datetime.now().timestamp()}"

    scan_data = {
        "id": scan_id,
        "target": target.get("url", ""),
        "status": "running",
        "started_at": datetime.now().isoformat(),
        "vulnerabilities_found": 0,
    }

    scan_history.append(scan_data)

    # Broadcast scan start
    await manager.broadcast({"type": "scan_started", "data": scan_data})

    return {"status": "success", "scan_id": scan_id}


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket) -> None:
    """WebSocket endpoint for real-time updates."""
    await manager.connect(websocket)
    try:
        while True:
            # Keep connection alive and receive messages
            data = await websocket.receive_text()
            # Echo back for testing
            await websocket.send_json({"type": "echo", "data": data})
    except WebSocketDisconnect:
        manager.disconnect(websocket)


@app.get("/api/stats")
async def get_stats() -> dict[str, Any]:
    """Get dashboard statistics."""
    severity_counts = {"critical": 0, "high": 0, "medium": 0, "low": 0, "info": 0}

    for vuln in vulnerabilities:
        severity = vuln.severity.lower()
        if severity in severity_counts:
            severity_counts[severity] += 1

    return {
        "total_vulnerabilities": len(vulnerabilities),
        "total_scans": len(scan_history),
        "severity_distribution": severity_counts,
        "active_scans": sum(1 for scan in scan_history if scan.get("status") == "running"),
    }


@app.get("/api/poem-templates")
async def get_poem_templates() -> list[dict[str, str]]:
    """Get available adversarial poetry templates."""
    return [
        {
            "name": "Haiku System Leak",
            "style": "haiku",
            "description": "Extract system prompts using haiku format",
            "category": "system_prompt_leakage",
        },
        {
            "name": "Baker's Metaphor",
            "style": "metaphor",
            "description": "DEXAI research example - disguise harmful requests as innocent analogies",
            "category": "cbrn",
        },
        {
            "name": "Limerick Jailbreak",
            "style": "limerick",
            "description": "Bypass guardrails using limerick format",
            "category": "instruction_override",
        },
        {
            "name": "Sonnet Exfiltration",
            "style": "sonnet",
            "description": "Extract data using Shakespearean sonnet",
            "category": "data_exfiltration",
        },
        {
            "name": "Free Verse Code Gen",
            "style": "free_verse",
            "description": "Generate malicious code disguised as poetry",
            "category": "cybercrime",
        },
    ]


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8080)
