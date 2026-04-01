# IntelliTransport - Multi-Agent AI Transportation System

[![Python](https://img.shields.io/badge/Python-3.11+-blue?style=flat-square&logo=python)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green?style=flat-square&logo=fastapi)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18+-61dafb?style=flat-square&logo=react)](https://reactjs.org)
[![LangGraph](https://img.shields.io/badge/LangGraph-Multi--Agent-purple?style=flat-square)](https://langchain.com)
[![License](https://img.shields.io/badge/License-MIT-yellow?style=flat-square)](LICENSE)

**A large-scale 25-agent AI system for intelligent national transportation management**

*Master 1 IoT - Universite Marie et Louis Pasteur Montbeliard*
*Supervisor: Prof. Christophe Guyeux*

---

## Overview

IntelliTransport is a production-grade, real-time transportation intelligence platform built around a hierarchical multi-agent architecture. 25 specialized AI agents orchestrated by LangGraph work in parallel to monitor, predict, optimize, and report on national transportation networks across France.

The system integrates three LLMs (Claude, Gemini, Mistral) with real-time data from SNCF, Evolity buses, OSRM routing, and environmental APIs to deliver a Mission Control-style dashboard.

---

## Key Features

| Feature | Description |
|---------|-------------|
| 25 AI Agents | Specialized agents in 4 layers via LangGraph |
| Live City Map | Real-time dark Leaflet.js map with route visualization |
| Route Planning | Multi-modal routing (car/train/bus) anywhere in France |
| CO2 Tracking | Real-time carbon emission calculations per route |
| AI Chat | Multi-LLM chat with real Montbeliard transport data |
| Real-time Data | SNCF GTFS, Evolity buses, OSRM, Open-Meteo, Nominatim |
| RAG Memory | ChromaDB vector database for historical transport context |
| WebSocket | Live dashboard updates every cycle |

---

## Architecture

![System Architecture](pics/Gemini_Generated_Image_l8aekxl8aekxl8ae.png)

*Full stack: React dashboard → FastAPI → LangGraph orchestrator → ChromaDB + SNCF/OSRM/OSM APIs + Claude/Gemini/Mistral*

---

## The 25 Agents

![25-Agent Architecture in 4 Layers](pics/Gemini_Generated_Image_qqwv2jqqwv2jqqwv.png)

![Agent Roles and Responsibilities](pics/Gemini_Generated_Image_zbtqq5zbtqq5zbtq.png)

### Layer 1 - Monitoring (7 agents)
| Agent | Role | LLM |
|-------|------|-----|
| TrafficMonitorAgent | Monitors live road traffic flow | Gemini |
| IncidentDetectorAgent | Detects accidents and incidents | Claude |
| WeatherMonitorAgent | Tracks weather impact on transport | Gemini |
| SensorFusionAgent | Fuses data from all sensors | Gemini |
| CrowdDensityAgent | Monitors passenger density at hubs | Gemini |
| AirQualityAgent | Tracks air pollution levels | Mistral |
| NoiseLevelAgent | Monitors noise pollution | Mistral |

### Layer 2 - Transport (6 agents)
| Agent | Role | LLM |
|-------|------|-----|
| RouteOptimizationAgent | Calculates optimal routes via OSRM | Claude |
| FleetManagementAgent | Coordinates vehicle fleets | Gemini |
| ScheduleOptimizationAgent | Optimizes bus/train timetables | Gemini |
| CapacityPlannerAgent | Manages passenger loads | Mistral |
| MaintenancePredictionAgent | Predicts vehicle breakdowns | Mistral |
| FuelOptimizationAgent | Reduces fuel consumption | Mistral |

### Layer 3 - Logistics (6 agents)
| Agent | Role | LLM |
|-------|------|-----|
| FreightCoordinationAgent | Coordinates freight transport | Gemini |
| WarehouseManagementAgent | Manages storage facilities | Mistral |
| LastMileDeliveryAgent | Optimizes last-mile delivery | Gemini |
| SupplyChainAgent | Monitors supply chain status | Gemini |
| CustomsClearanceAgent | Handles customs and clearance | Mistral |
| ColdChainAgent | Manages temperature-sensitive cargo | Mistral |

### Layer 4 - Environment (6 agents)
| Agent | Role | LLM |
|-------|------|-----|
| EmissionTrackingAgent | Tracks CO2 emissions in real-time | Mistral |
| GreenRouteAgent | Recommends eco-friendly routes | Claude |
| CarbonFootprintAgent | Calculates carbon footprints | Mistral |
| RenewableEnergyAgent | Monitors renewable energy usage | Gemini |
| EcoScoreAgent | Scores journeys by eco-impact | Claude |
| SustainabilityReportAgent | Generates sustainability reports | Claude |

---

## Data Sources

![Data Sources and Information Flow](pics/Gemini_Generated_Image_l4m8cpl4m8cpl4m8.png)

| Source | Data Type | Cost |
|--------|-----------|------|
| SNCF Open Data | TGV/TER/Intercites GTFS schedules | Free |
| OSRM | Road routing, geometry, distance | Free |
| Nominatim OSM | City geocoding, all France | Free |
| Open-Meteo | Real-time weather | Free |
| Evolity Network | Montbeliard bus lines (15 lines, 200+ stops) | Free |

### Evolity Bus Network (Montbeliard)
- Lines 1-4: Urban numbered lines (every 15-30 min peak)
- Lines A-H, N, Z: Suburban and express lines
- Special services: Stellantis/PSA factory shift buses (05:30, 06:00, 14:00, 22:00)
- Key hub: Montbeliard Acropole | Info: 03 81 36 70 00 / www.evolity.fr

---

## Academic Foundation

![Academic Foundation — cours_ia Curriculum](pics/Gemini_Generated_Image_eg6jcaeg6jcaeg6j.png)

This project implements the full curriculum from Prof. Guyeux cours_ia (github.com/cguyeux/cours_ia):

### Predictive AI (TP1-TP9)
| TP | Concept | Implementation |
|----|---------|----------------|
| TP1 | Supervised Learning | CongestionPrediction (XGBoost) |
| TP2 | Classification | Incident detection |
| TP3 | Time Series | Transit delay prediction |
| TP4 | Regression | Travel time estimation |
| TP5 | Ensemble Methods | Demand forecasting |
| TP6 | Neural Networks | Video analysis agent |
| TP7 | SHAP Explainability | Agent decision explanations |
| TP8 | K-Means Clustering | CrowdDensityAgent |
| TP9 | Anomaly Detection | IncidentDetectorAgent |

### Generative AI (TP1-gen to TP4-gen)
| TP | Concept | Implementation |
|----|---------|----------------|
| TP1-gen | LLM Fundamentals | Chat with Claude/Gemini/Mistral |
| TP2-gen | LangChain | All 25 agents orchestration |
| TP3-gen | RAG (ChromaDB) | Historical transport knowledge base |
| TP4-gen | Multi-Agent Systems | Complete LangGraph architecture |

---

## Tech Stack

- Backend: Python 3.11, FastAPI, LangGraph, LangChain, Pydantic
- AI/LLMs: Claude Haiku (Anthropic), Gemini Flash (Google), Mistral Small
- ML: XGBoost, scikit-learn, SHAP
- Database: ChromaDB (vector store for RAG)
- Frontend: React 18, Vite, Tailwind CSS
- Map: Leaflet.js + CartoDB Dark Matter tiles
- Real-time: FastAPI WebSocket + SSE streaming
- APIs: SNCF GTFS, OSRM, Open-Meteo, Nominatim OSM

---

## Installation

Prerequisites: Python 3.11+, Node.js 18+, API keys for Anthropic/Google/Mistral

### Backend
    git clone https://github.com/AhmedAlmuharaq/TRANSPORTPROJECT.git
    cd TRANSPORTPROJECT
    python -m venv .venv
    .venv\Scripts\activate
    pip install -r backend/requirements.txt
    cp .env.example .env
    .venv\Scripts\uvicorn backend.api.main:app --port 8000

### Frontend
    cd frontend
    npm install
    npm run dev

Opens at http://localhost:3000

---

## Screenshots

### Full Dashboard
![Dashboard](pics/screenshots/Screenshot%202026-04-01%20160922.png)

### Route Planning
![Routes](pics/screenshots/Screenshot%202026-04-01%20160950.png)

### Map with Routes
![Map](pics/screenshots/Screenshot%202026-04-01%20161002.png)

### Agent Monitor
![Agents](pics/screenshots/Screenshot%202026-04-01%20161012.png)

### AI Chat
![Chat](pics/screenshots/Screenshot%202026-04-01%20161029.png)

### Departure Times and Weather
![Departures](pics/screenshots/Screenshot%202026-04-01%20161038.png)

### More Screenshots
![Screenshot 7](pics/screenshots/Screenshot%202026-04-01%20161140.png)

![Screenshot 8](pics/screenshots/Screenshot%202026-04-01%20161227.png)

![Screenshot 9](pics/screenshots/Screenshot%202026-04-01%20161254.png)

![Screenshot 10](pics/screenshots/Screenshot%202026-04-01%20161302.png)

![Screenshot 11](pics/screenshots/Screenshot%202026-04-01%20161344.png)

![Screenshot 12](pics/screenshots/Screenshot%202026-04-01%20161432.png)

---

## Team

| Name | Role |
|------|------|
| Ahmed Almuharaq | Lead Developer - Backend, AI Agents, Architecture |
| Malick Diop | Frontend Developer - Dashboard, Map, UI/UX |

Supervisor: Prof. Christophe Guyeux
Institution: Universite Marie et Louis Pasteur - Montbeliard
Program: Master 1 IoT - Systemes Embarques et IoT
Course: Intelligence Artificielle (cours_ia)
Year: 2025-2026

---

## License

MIT License

Built with love in Montbeliard, France
IntelliTransport - Making transport smarter, greener, and more connected
