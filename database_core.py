"""
Database Core Module for StockSphere DDBMS.

This module handles all database operations including:
- Database initialization and schema creation
- Data insertion with fragmentation logic (horizontal and vertical)
- Distributed query processing with UNION operations
- Transaction management
- Distributed join operations for integrated views
"""

import sqlite3
import os
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from contextlib import contextmanager

from settings import (
    DB_DIR, DB_WAREHOUSE_EAST, DB_WAREHOUSE_WEST, DB_LOGISTICS_HUB,
    WAREHOUSE_NODES, ALL_DBS
)


@contextmanager
def get_db_connection(db_path: Path):
    """
    Context manager for database connections.
    
    Ensures proper connection handling with automatic commit/rollback
    and connection cleanup.
    """
    conn = None
    try:
        conn = sqlite3.connect(str(db_path))
        conn.row_factory = sqlite3.Row
        yield conn
        conn.commit()
    except sqlite3.Error as e:
        if conn:
            conn.rollback()
        raise e
    finally:
        if conn:
            conn.close()


def setup_databases() -> None:
    """
    Initialize all database files and create schemas.
    
    This function implements the fragmentation strategy:
    - Horizontal Fragmentation: Products table split between Warehouse EAST and WEST
    - Vertical Fragmentation: Supplier info split between warehouse DBs and logistics hub
    """
    try:
        DB_DIR.mkdir(parents=True, exist_ok=True)
        print(f"[OK] Database directory created/verified at: {DB_DIR}")
        
        # Initialize Warehouse EAST database
        print("\n[Node: Warehouse EAST] Initializing database...")
        with get_db_connection(DB_WAREHOUSE_EAST) as conn:
            cursor = conn.cursor()
            
            # Create products table (horizontal fragmentation)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS products (
                    sku TEXT PRIMARY KEY,
                    product_name TEXT NOT NULL,
                    category TEXT NOT NULL,
                    warehouse_id TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Create suppliers_info table (vertical fragmentation - part 1)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS suppliers_info (
                    supplier_id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    category TEXT NOT NULL,
                    warehouse_id TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            print("[OK] Warehouse EAST schemas created successfully")
        
        # Initialize Warehouse WEST database
        print("\n[Node: Warehouse WEST] Initializing database...")
        with get_db_connection(DB_WAREHOUSE_WEST) as conn:
            cursor = conn.cursor()
            
            # Create products table (horizontal fragmentation)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS products (
                    sku TEXT PRIMARY KEY,
                    product_name TEXT NOT NULL,
                    category TEXT NOT NULL,
                    warehouse_id TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Create suppliers_info table (vertical fragmentation - part 1)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS suppliers_info (
                    supplier_id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    category TEXT NOT NULL,
                    warehouse_id TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            print("[OK] Warehouse WEST schemas created successfully")
        
        # Initialize Logistics Hub database
        print("\n[Node: Logistics Hub] Initializing database...")
        with get_db_connection(DB_LOGISTICS_HUB) as conn:
            cursor = conn.cursor()
            
            # Create suppliers_contracts table (vertical fragmentation - part 2)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS suppliers_contracts (
                    supplier_id TEXT PRIMARY KEY,
                    tax_id TEXT NOT NULL UNIQUE,
                    compliance_status BOOLEAN NOT NULL DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            print("[OK] Logistics Hub schemas created successfully")
        
        print("\n" + "="*60)
        print("[OK] All databases initialized successfully!")
        print("="*60)
        
    except OSError as e:
        raise OSError(f"Failed to create database directory: {e}")
    except sqlite3.Error as e:
        raise sqlite3.Error(f"Database initialization failed: {e}")


def add_product(name: str, category: str, warehouse_id: str) -> None:
    """
    Add a new product record with horizontal fragmentation logic.
    
    The product is inserted into the appropriate warehouse database based
    on the warehouse_id, demonstrating horizontal fragmentation.
    """
    warehouse_id = warehouse_id.upper()
    if warehouse_id not in WAREHOUSE_NODES:
        raise ValueError(f"Invalid warehouse_id: {warehouse_id}. Must be 'EAST' or 'WEST'")
    
    db_path = WAREHOUSE_NODES[warehouse_id]
    
    try:
        print(f"\n[DDBMS] Routing product to Node: Warehouse {warehouse_id}")
        
        with get_db_connection(db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute(
                "SELECT COUNT(*) FROM products WHERE warehouse_id = ?",
                (warehouse_id,)
            )
            count = cursor.fetchone()[0]
            sku = f"SKU{warehouse_id[0]}{count + 1:04d}"
            
            cursor.execute("""
                INSERT INTO products (sku, product_name, category, warehouse_id)
                VALUES (?, ?, ?, ?)
            """, (sku, name, category, warehouse_id))
            
            print(f"[OK] Product added successfully!")
            print(f"  SKU: {sku}")
            print(f"  Name: {name}")
            print(f"  Category: {category}")
            print(f"  Warehouse: {warehouse_id}")
            print(f"  Node: {db_path.name}")
            
    except sqlite3.IntegrityError as e:
        raise sqlite3.IntegrityError(f"Product SKU already exists: {e}")
    except sqlite3.Error as e:
        raise sqlite3.Error(f"Failed to add product: {e}")


def add_supplier(
    supplier_id: str,
    name: str,
    category: str,
    tax_id: str,
    warehouse_id: str,
    compliance_status: bool = True
) -> None:
    """
    Add a new supplier with vertical fragmentation logic.
    
    This performs a distributed transaction:
    1. Inserts contact info into the appropriate warehouse database
    2. Inserts contract info into the central logistics hub
    """
    warehouse_id = warehouse_id.upper()
    if warehouse_id not in WAREHOUSE_NODES:
        raise ValueError(f"Invalid warehouse_id: {warehouse_id}. Must be 'EAST' or 'WEST'")
    
    db_path = WAREHOUSE_NODES[warehouse_id]
    
    print(f"\n[DDBMS] Starting distributed transaction for supplier: {supplier_id}")
    print(f"[DDBMS] Target nodes: Warehouse {warehouse_id}, Logistics Hub")
    
    # Phase 1: Insert into warehouse database (info)
    try:
        print(f"\n[Transaction Phase 1] Inserting supplier info into Warehouse {warehouse_id}")
        with get_db_connection(db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO suppliers_info (supplier_id, name, category, warehouse_id)
                VALUES (?, ?, ?, ?)
            """, (supplier_id, name, category, warehouse_id))
        print("[OK] Phase 1 complete: Supplier info inserted")
        
    except sqlite3.IntegrityError as e:
        raise sqlite3.IntegrityError(
            f"Supplier ID already exists in Warehouse {warehouse_id}: {e}"
        )
    except sqlite3.Error as e:
        raise sqlite3.Error(f"Failed to insert supplier info: {e}")
    
    # Phase 2: Insert into logistics hub (contracts)
    try:
        print(f"[Transaction Phase 2] Inserting contract into Logistics Hub")
        with get_db_connection(DB_LOGISTICS_HUB) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO suppliers_contracts (supplier_id, tax_id, compliance_status)
                VALUES (?, ?, ?)
            """, (supplier_id, tax_id, 1 if compliance_status else 0))
        print("[OK] Phase 2 complete: Contract inserted")
        
    except sqlite3.IntegrityError as e:
        print(f"[FAIL] Phase 2 failed: {e}")
        print("[DDBMS] WARNING: Partial transaction - info exists but contract missing")
        raise sqlite3.IntegrityError(
            f"Tax ID already exists or supplier already registered: {e}"
        )
    except sqlite3.Error as e:
        print(f"[FAIL] Phase 2 failed: {e}")
        raise sqlite3.Error(f"Failed to insert supplier contract: {e}")
    
    print("\n" + "="*60)
    print("[OK] Distributed transaction completed successfully!")
    print("="*60)
    print(f"  Supplier ID: {supplier_id}")
    print(f"  Name: {name}")
    print(f"  Category: {category}")
    print(f"  Tax ID: {tax_id}")
    print(f"  Warehouse: {warehouse_id}")
    print(f"  Compliant: {'Yes' if compliance_status else 'No'}")


def execute_distributed_query(query: str) -> List[Dict[str, Any]]:
    """
    Execute a query across all relevant database nodes.
    
    Implements distributed query processing:
    1. Parses the query to identify the target table
    2. Executes the query on all relevant nodes
    3. Performs a UNION operation on the results
    """
    query = query.strip()
    if not query.upper().startswith("SELECT"):
        raise ValueError("Only SELECT queries are supported")
    
    query_upper = query.upper()
    print("\n[DDBMS] Analyzing query...")
    print(f"Query: {query}")
    
    if "FROM PRODUCTS" in query_upper or "FROM `PRODUCTS`" in query_upper:
        target_dbs = [DB_WAREHOUSE_EAST, DB_WAREHOUSE_WEST]
        table_name = "products"
        print(f"[DDBMS] Target table: {table_name}")
        print(f"[DDBMS] Target nodes: Warehouse EAST, Warehouse WEST (horizontal fragmentation)")
    elif "FROM SUPPLIERS_INFO" in query_upper:
        target_dbs = [DB_WAREHOUSE_EAST, DB_WAREHOUSE_WEST]
        table_name = "suppliers_info"
        print(f"[DDBMS] Target table: {table_name}")
        print(f"[DDBMS] Target nodes: Warehouse EAST, Warehouse WEST (horizontal fragmentation)")
    elif "FROM SUPPLIERS_CONTRACTS" in query_upper:
        target_dbs = [DB_LOGISTICS_HUB]
        table_name = "suppliers_contracts"
        print(f"[DDBMS] Target table: {table_name}")
        print(f"[DDBMS] Target node: Logistics Hub (centralized)")
    else:
        raise ValueError(
            "Could not identify table in query. Supported tables: "
            "products, suppliers_info, suppliers_contracts"
        )
    
    all_results = []
    
    for db_path in target_dbs:
        node_name = db_path.stem.replace("_", " ").title()
        print(f"\n[DDBMS] Executing query on Node: {node_name}")
        
        try:
            with get_db_connection(db_path) as conn:
                cursor = conn.cursor()
                cursor.execute(query)
                rows = cursor.fetchall()
                for row in rows:
                    all_results.append(dict(row))
                print(f"[OK] Retrieved {len(rows)} record(s) from {node_name}")
                
        except sqlite3.Error as e:
            print(f"[FAIL] Query failed on {node_name}: {e}")
            raise sqlite3.Error(f"Query execution failed on {node_name}: {e}")
    
    print(f"\n[DDBMS] Performing UNION operation on result sets")
    print(f"[DDBMS] Total records after UNION: {len(all_results)}")
    
    return all_results


def get_supplier_details(supplier_id: str) -> Optional[Dict[str, Any]]:
    """
    Retrieve complete supplier details using distributed join.
    
    Demonstrates schema integration by performing a distributed join:
    1. Query info from the appropriate warehouse database
    2. Query contract from the logistics hub
    3. Integrate the results into a unified view
    """
    print(f"\n[DDBMS] Performing distributed join for supplier: {supplier_id}")
    
    info = None
    contract_info = None
    
    print("[DDBMS] Phase 1: Querying supplier information")
    for warehouse_id, db_path in WAREHOUSE_NODES.items():
        node_name = f"Warehouse {warehouse_id}"
        print(f"  Checking {node_name}...")
        
        try:
            with get_db_connection(db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT supplier_id, name, category, warehouse_id, created_at
                    FROM suppliers_info
                    WHERE supplier_id = ?
                """, (supplier_id,))
                
                row = cursor.fetchone()
                if row:
                    info = dict(row)
                    print(f"  [OK] Info found in {node_name}")
                    break
        except sqlite3.Error as e:
            raise sqlite3.Error(f"Failed to query {node_name}: {e}")
    
    if not info:
        print("  [FAIL] Supplier not found in any warehouse database")
        return None
    
    print("[DDBMS] Phase 2: Querying contract from Logistics Hub")
    try:
        with get_db_connection(DB_LOGISTICS_HUB) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT supplier_id, tax_id, compliance_status, created_at
                FROM suppliers_contracts
                WHERE supplier_id = ?
            """, (supplier_id,))
            
            row = cursor.fetchone()
            if row:
                contract_info = dict(row)
                print("  [OK] Contract found in Logistics Hub")
            else:
                print("  [WARN] Warning: Contract not found (data inconsistency)")
    except sqlite3.Error as e:
        raise sqlite3.Error(f"Failed to query Logistics Hub: {e}")
    
    print("[DDBMS] Phase 3: Integrating data from multiple nodes")
    
    integrated_record = {
        **info,
        "tax_id": contract_info.get("tax_id") if contract_info else "N/A",
        "compliance_status": bool(contract_info.get("compliance_status")) if contract_info else False,
    }
    
    print("[OK] Distributed join completed successfully")
    
    return integrated_record


def format_results_table(results: List[Dict[str, Any]]) -> str:
    """Format query results as a pretty-printed table."""
    if not results:
        return "No results found."
    
    columns = list(results[0].keys())
    col_widths = {}
    for col in columns:
        max_width = len(col)
        for row in results:
            value = str(row.get(col, ""))
            max_width = max(max_width, len(value))
        col_widths[col] = min(max_width + 2, 50)
    
    lines = []
    header = " | ".join(col.ljust(col_widths[col]) for col in columns)
    separator = "-+-".join("-" * col_widths[col] for col in columns)
    
    lines.append(header)
    lines.append(separator)
    
    for row in results:
        row_str = " | ".join(
            str(row.get(col, "")).ljust(col_widths[col]) for col in columns
        )
        lines.append(row_str)
    
    return "\n".join(lines)


def print_supplier_details(supplier_info: Dict[str, Any]) -> None:
    """Pretty-print supplier details."""
    print("\n" + "="*60)
    print("SUPPLIER DETAILS (Integrated View)")
    print("="*60)
    print(f"Supplier ID:     {supplier_info.get('supplier_id', 'N/A')}")
    print(f"Name:            {supplier_info.get('name', 'N/A')}")
    print(f"Category:        {supplier_info.get('category', 'N/A')}")
    print(f"Warehouse:       {supplier_info.get('warehouse_id', 'N/A')}")
    print(f"Tax ID:          {supplier_info.get('tax_id', 'N/A')}")
    print(f"Compliance:      {'Yes' if supplier_info.get('compliance_status') else 'No'}")
    print(f"Registered At:   {supplier_info.get('created_at', 'N/A')}")
    print("="*60)