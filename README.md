
# TRIPWIRE

Global Phosphate Intelligence Platform

## Overview

TRIPWIRE is an independent geopolitical and strategic
resource intelligence platform designed to investigate
the global phosphate and fertilizer supply chain.

## Objectives

- Map strategic industrial assets.
- Analyse global supply chain dependencies.
- Monitor geopolitical and economic disruptions.
- Maintain traceable intelligence sources.
- Support evidence-based risk assessments.

## Current Version: 0.1.0

- SQLite intelligence database
- Seven database tables
- Initial Moroccan phosphate supply chain dataset
- Seven Streamlit dashboard pages
- Ten automated database tests
- Duplicate prevention and integrity validation

## Technology Stack

- Python
- SQLite
- Streamlit
- Pandas
- Plotly
- Pytest

## Installation

pip install -r requirements.txt

## Initialize Database

python -m database.seed

## Run Application

python -m streamlit run app.py

## Run Tests

python -m pytest -v

## Current Limitations

- Limited geographic coverage
- Independent source verification pending
- No automated intelligence collection
- No AI analysis or risk scoring
- No geographic visualization

## Development Roadmap

- V0.2: Global Atlas
- V0.3: Detailed Moroccan supply chain
- V0.4: Global market and trade intelligence
- V0.5: Automated intelligence collection
- V0.6: AI intelligence processing
- V0.7: Risk assessment engine
- V0.8: Scenario simulation
- V0.9: Intelligence reports
- V1.0: Public intelligence platform
