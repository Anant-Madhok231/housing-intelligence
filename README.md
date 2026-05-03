# UC Davis Housing Intelligence Platform

## Overview

This project collects housing data, processes it, stores it in a database, and displays insights through a dashboard.

## Architecture

scraper → cleaning → database → dashboard

## Tech Stack

* Python
* BeautifulSoup
* pandas
* SQLAlchemy
* SQLite
* Streamlit
* Plotly

## How to Run

1. pip install -r requirements.txt
2. python scraper/scraper.py
3. python pipeline/clean.py
4. python pipeline/load.py
5. streamlit run app/dashboard.py

## Features

* automated data collection
* structured pipeline
* database storage
* interactive dashboard
