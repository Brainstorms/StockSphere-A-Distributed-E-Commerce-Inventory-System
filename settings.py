"""
Configuration file for StockSphere Distributed Inventory System.

This module defines all constants and configuration parameters used across
the application, including database file paths and system settings.
"""

import os
from pathlib import Path

# Base directory for the project
BASE_DIR = Path(__file__).parent

# Database directory path
DB_DIR = BASE_DIR / "inventory_data"

# Database file paths for distributed nodes
DB_WAREHOUSE_EAST = DB_DIR / "warehouse_EAST.db"
DB_WAREHOUSE_WEST = DB_DIR / "warehouse_WEST.db"
DB_LOGISTICS_HUB = DB_DIR / "logistics_hub.db"

# List of all database files for easy iteration
ALL_DBS = [DB_WAREHOUSE_EAST, DB_WAREHOUSE_WEST, DB_LOGISTICS_HUB]

# Warehouse node mapping
WAREHOUSE_NODES = {
    "EAST": DB_WAREHOUSE_EAST,
    "WEST": DB_WAREHOUSE_WEST
}

# Application metadata
APP_NAME = "StockSphere"
APP_VERSION = "1.0.0"
APP_DESCRIPTION = "Distributed E-Commerce Inventory CLI"