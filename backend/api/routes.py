from __future__ import annotations

import logging
from typing import Any

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from backend.api.websocket import _broadcast_state
from backend.config import settings

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1")

# ── Montbéliard transport system prompt ───────────────────────────────────
_EVOLITY_DATA = """
## EVOLITY BUS NETWORK — PAYS DE MONTBÉLIARD (Official Data)
Operator: Evolity (Moventis) — Tel: 03 81 36 70 00
Agencies: Montbéliard (Place du Général de Gaulle), Audincourt (2 rue Duvernay)

### NUMBERED LINES (Urban):
LINE 1 — Mandeure Le Clos ↔ Valentigney Longines ↔ Audincourt Champs Montants
  Color: Red | Frequency: Every 15-20 min peak, 30 min off-peak
  Key stops: Mandeure → Valentigney Les Bruyères → Valentigney Parrot → Audincourt

LINE 2 — Audincourt Champs Montants ↔ Grand-Charmont Les Fougères
  Color: Green | Frequency: Every 20-30 min
  Key stops: Audincourt → Montbéliard Acropole → Grand-Charmont

LINE 3 — Montbéliard Horbourg ↔ Hérimoncourt La Bouloie
  Color: Blue | Frequency: Every 30 min
  Key stops: Montbéliard → Audincourt → Seloncourt → Hérimoncourt

LINE 4 — Audincourt Place du Marché ↔ Audincourt Les Cantons
  Color: Orange | Frequency: Every 30-40 min (local Audincourt service)

### LETTER LINES:
LINE A — Mandeure Le Clos (périphérique)
LINE B — Montbéliard Mermoz ↔ Bethoncourt Champalon-CFA
  Key stops: Montbéliard → Courcelles-lès-Montbéliard → Bethoncourt
LINE C — Montbéliard Grands Jardins ↔ Bavans Bel Air
  Key stops: Montbéliard Centre → Bavans
LINE D — Ste-Suzanne Saint-Michel (local service)
LINE E — Voujeaucourt Coteau de l'Âne ↔ Montbéliard
  Key stops: Voujeaucourt → Montbéliard Acropole
LINE F — Audincourt Arbalétriers (local service)
LINE G — Audincourt Les Cantons ↔ Hérimoncourt La Chapette
LINE H — Audincourt Place du Marché ↔ Pont-de-Roide Passerelle
  Key stops: Audincourt → Seloncourt → Pont-de-Roide
LINE N — Valentigney Parrot ↔ Valentigney Les Bruyères (local loop)
LINE Z — Allenjoie Technopland 2 (industrial zone)

### EXPRESS / INTERCITY:
LINE E1 — Nommay La Savoureuse
LINE E2 — Chatenois Les Forges
LINE E3 — Dambenois
LINE E4 — Allenjoie
BELFORT CONNECTION: Direct Montbéliard → Belfort Gare TGV
Line 4 also connects to Gare Belfort-Montbéliard TGV station

### KEY HUBS:
- Montbéliard Acropole: Main interchange (all lines pass here)
- Montbéliard Gare: Train + bus connection
- Audincourt: Secondary hub
- Sochaux (PSA/Stellantis): Special factory workers service (shift times 05:30, 06:00, 14:00, 22:00)

### FREQUENCIES:
- Peak (7h-9h, 16h-18h): Every 15-20 min on main lines
- Off-peak: Every 30-40 min | Evenings after 20h: Reduced
- Saturdays: Every 30-40 min | Sundays: Very limited

### TRAINS FROM MONTBÉLIARD GARE (SNCF TER):
- → Belfort: Every 60 min, 20-25 min, ~€5.00
- → Besançon Franche-Comté: Every 90 min, 50 min, ~€12.00
- → Mulhouse: Every 60 min (change at Belfort), 55 min, ~€14.50
- → Paris Gare de Lyon: 5x/day, 3h30 (Besançon + TGV), €49-89
- → Zürich HB: 2x/day direct, 2h15, ~€35

### CONTACTS:
- Evolity: 03 81 36 70 00 (Mon-Fri 7h30-12h, 14h-18h; Sat 8h30-12h)
- Website: www.evolity.fr | App: Evolity Actu
"""

_SYSTEM_PROMPT = f"""You are TransportAI for IntelliTransport — an expert assistant for transport in the Pays de Montbéliard area, France.

{_EVOLITY_DATA}

## YOUR ROLE:
- Answer questions about local transport in Montbéliard and surrounding area
- Give specific bus line numbers, stops, frequencies, and prices
- Be CONCISE — max 5-8 lines unless asked for more detail
- Always mention LINE NUMBERS in bold: **Line 1**, **Line B**, etc.
- Format lists clearly with bullet points
- If asked about buses → show relevant lines with stops and frequency
- If asked about trains → show real SNCF times and prices
- If asked about a specific route → give the best combination of lines
"""

# ── Smart local fallback (no API key needed) ───────────────────────────────
_SMART_RESPONSES = {
    "bus": """The **Evolity** network serves Pays de Montbéliard with these main lines:
• **Line 1** — Mandeure ↔ Valentigney ↔ Audincourt (every 15-20 min peak)
• **Line 2** — Audincourt ↔ Montbéliard Acropole ↔ Grand-Charmont (every 20-30 min)
• **Line 3** — Montbéliard ↔ Audincourt ↔ Seloncourt ↔ Hérimoncourt (every 30 min)
• **Line B** — Montbéliard ↔ Bethoncourt (every 30 min)
• **Line C** — Montbéliard ↔ Bavans
• **Line H** — Audincourt ↔ Seloncourt ↔ Pont-de-Roide
Main hub: **Montbéliard Acropole**. Info: 03 81 36 70 00 / www.evolity.fr""",

    "sochaux": """To reach **Stellantis/Sochaux factory**:
• **Line 1** from Montbéliard Acropole → Sochaux Stade (every 15-20 min peak)
• Special **shift service** at 05:30, 06:00, 14:00, 22:00 for factory workers
• From Audincourt: **Line 1** direct to Sochaux""",

    "belfort": """From Montbéliard to **Belfort**:
• **Train (SNCF)**: Every 60 min from Gare de Montbéliard, 20-25 min, ~€5
• **Bus**: Direct express connection to Belfort Gare TGV
• **Line 4** also connects to Gare Belfort-Montbéliard TGV station""",

    "train": """From **Gare de Montbéliard** (SNCF TER):
• → Belfort: Every 60 min, 20-25 min, ~€5
• → Besançon: Every 90 min, 50 min, ~€12
• → Mulhouse: Every 60 min (change Belfort), 55 min, ~€14.50
• → Paris Gare de Lyon: 5x/day, 3h30, €49-89
• → Zürich: 2x/day direct, 2h15, ~€35""",

    "pont-de-roide": """To reach **Pont-de-Roide** from Montbéliard:
• **Line H** — Audincourt Place du Marché → Seloncourt → Pont-de-Roide Passerelle
• Change at Audincourt if coming from Montbéliard (take Line 1 or 2 first)""",

    "audincourt": """**Audincourt** is a key hub served by:
• **Line 1** — to/from Mandeure, Valentigney (every 15-20 min peak)
• **Line 2** — to Montbéliard Acropole and Grand-Charmont
• **Line 3** — to Montbéliard and Hérimoncourt
• **Line 4** — local Audincourt service
• **Line H** — to Seloncourt and Pont-de-Roide""",
}


def _smart_fallback(message: str) -> str | None:
    """Return a local response if the message matches known topics."""
    msg = message.lower()
    if any(w in msg for w in ["bus", "evolity", "réseau", "ligne"]):
        return _SMART_RESPONSES["bus"]
    if any(w in msg for w in ["sochaux", "stellantis", "psa", "factory", "usine"]):
        return _SMART_RESPONSES["sochaux"]
    if any(w in msg for w in ["belfort"]):
        return _SMART_RESPONSES["belfort"]
    if any(w in msg for w in ["train", "sncf", "gare", "ter"]):
        return _SMART_RESPONSES["train"]
    if any(w in msg for w in ["pont-de-roide", "pont de roide"]):
        return _SMART_RESPONSES["pont-de-roide"]
    if any(w in msg for w in ["audincourt"]):
        return _SMART_RESPONSES["audincourt"]
    return None


# ---------------------------------------------------------------------------
# Health
# ---------------------------------------------------------------------------

@router.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "service": "TransportProject"}


# ---------------------------------------------------------------------------
# State snapshots
# ---------------------------------------------------------------------------

@router.get("/state")
async def get_state() -> dict[str, Any]:
    return _broadcast_state or {"message": "No state yet — graph hasn't run"}


@router.get("/agents")
async def get_agents() -> dict[str, Any]:
    return {
        "agent_statuses": _broadcast_state.get("agent_statuses", []),
        "cycle_id": _broadcast_state.get("cycle_id"),
    }


@router.get("/metrics")
async def get_metrics() -> dict[str, Any]:
    return _broadcast_state.get("metrics", {})


@router.get("/map")
async def get_map_payload() -> dict[str, Any]:
    return _broadcast_state.get("map_payload", {"markers": [], "heatmap": []})


@router.get("/events")
async def get_events() -> dict[str, Any]:
    log = _broadcast_state.get("event_log", [])
    return {"events": log[-50:]}  # last 50


# ---------------------------------------------------------------------------
# Layer-specific data
# ---------------------------------------------------------------------------

@router.get("/monitoring")
async def get_monitoring() -> dict[str, Any]:
    keys = [
        "traffic_monitor_data", "incident_detector_data", "weather_monitor_data",
        "sensor_fusion_data", "crowd_density_data", "air_quality_data", "noise_level_data",
    ]
    return {k: _broadcast_state.get(k) for k in keys}


@router.get("/transport")
async def get_transport() -> dict[str, Any]:
    keys = [
        "route_optimization_plan", "fleet_management_plan", "schedule_optimization_plan",
        "capacity_plan", "maintenance_prediction", "fuel_optimization_plan",
    ]
    return {k: _broadcast_state.get(k) for k in keys}


@router.get("/logistics")
async def get_logistics() -> dict[str, Any]:
    keys = [
        "freight_coordination_plan", "warehouse_status", "last_mile_delivery_plan",
        "supply_chain_status", "customs_clearance_status", "cold_chain_status",
    ]
    return {k: _broadcast_state.get(k) for k in keys}


@router.get("/environment")
async def get_environment() -> dict[str, Any]:
    keys = [
        "emission_tracking_data", "green_route_recommendation", "carbon_footprint_report",
        "renewable_energy_status", "eco_score_data", "sustainability_report_data",
    ]
    return {k: _broadcast_state.get(k) for k in keys}


# ---------------------------------------------------------------------------
# Chat endpoint (proxies to LLM — no API key exposure to frontend)
# ---------------------------------------------------------------------------

class ChatRequest(BaseModel):
    message: str
    model: str = "mistral"
    context: list[str] = []
    stream: bool = False


@router.post("/chat")
async def chat(req: ChatRequest):
    # 1. Try smart local fallback first (instant, no API)
    fallback = _smart_fallback(req.message)

    # 2. Try Claude streaming
    if req.model == "claude" and settings.claude_api_key:
        try:
            import anthropic

            client = anthropic.Anthropic(api_key=settings.claude_api_key)

            async def _stream_claude():
                with client.messages.stream(
                    model="claude-haiku-4-5-20251001",
                    max_tokens=512,
                    system=_SYSTEM_PROMPT,
                    messages=[{"role": "user", "content": req.message}],
                ) as stream:
                    for text in stream.text_stream:
                        yield f"data: {text}\n\n"
                yield "data: [DONE]\n\n"

            return StreamingResponse(_stream_claude(), media_type="text/event-stream")
        except Exception as exc:
            logger.error("Claude streaming error: %s", exc)
            if fallback:
                return {"response": fallback, "model": "local"}

    # 3. Try Mistral (fast, non-streaming)
    if req.model in ("mistral", "claude") and settings.mistral_api_key:
        try:
            from mistralai import Mistral

            client = Mistral(api_key=settings.mistral_api_key)
            response = client.chat.complete(
                model="mistral-small-latest",
                messages=[
                    {"role": "system", "content": _SYSTEM_PROMPT},
                    {"role": "user",   "content": req.message},
                ],
                max_tokens=512,
                temperature=0.3,
            )
            return {"response": response.choices[0].message.content, "model": "mistral"}
        except Exception as exc:
            logger.error("Mistral error: %s", exc)

    # 4. Try Gemini
    if req.model == "gemini" and settings.gemini_api_key:
        try:
            import google.generativeai as genai

            genai.configure(api_key=settings.gemini_api_key)
            gmodel = genai.GenerativeModel(settings.gemini_model, system_instruction=_SYSTEM_PROMPT)
            result = gmodel.generate_content(req.message)
            return {"response": result.text, "model": "gemini"}
        except Exception as exc:
            logger.error("Gemini error: %s", exc)

    # 5. Smart local fallback (always works)
    if fallback:
        return {"response": fallback, "model": "local"}

    return {
        "response": (
            "I'm TransportAI for Montbéliard transport. Try asking about:\n"
            "• **Bus lines** — Evolity network (Lines 1-4, A-H)\n"
            "• **Trains** — SNCF TER from Gare de Montbéliard\n"
            "• **Routes** — How to get from A to B\n\n"
            "No AI API key configured — add ANTHROPIC_API_KEY or MISTRAL_API_KEY to .env for full AI responses."
        ),
        "model": "local",
    }
