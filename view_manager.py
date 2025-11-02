"""
View Management Module for StockSphere ADBMS.

This module implements comprehensive view management for distributed databases:
1. View Definition and Creation
2. Materialized Views
3. View Updates and Maintenance
4. View Integration across distributed nodes
"""

import sqlite3
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path
from dataclasses import dataclass
from datetime import datetime
from enum import Enum

from settings import DB_WAREHOUSE_EAST, DB_WAREHOUSE_WEST, DB_LOGISTICS_HUB
from database_core import get_db_connection


class ViewType(Enum):
    """Types of database views"""
    VIRTUAL = "Virtual View"
    MATERIALIZED = "Materialized View"
    DISTRIBUTED = "Distributed View"


@dataclass
class ViewDefinition:
    """Definition of a database view"""
    view_name: str
    view_type: ViewType
    query: str
    base_tables: List[str]
    nodes: List[str]
    description: str
    created_at: str = ""
    last_refreshed: str = ""
    is_updatable: bool = False


class ViewManager:
    """
    Manages views in the distributed database system.
    """
    
    def __init__(self):
        self.views: Dict[str, ViewDefinition] = {}
        self._initialize_system_views()
    
    def _initialize_system_views(self) -> None:
        """Initialize predefined system views."""
        
        # View 1: All Products (Distributed View)
        self.views['all_products'] = ViewDefinition(
            view_name='all_products',
            view_type=ViewType.DISTRIBUTED,
            query="SELECT * FROM products",
            base_tables=['products'],
            nodes=['Warehouse_EAST', 'Warehouse_WEST'],
            description="Unified view of all products across all warehouses"
        )
        
        # View 2: Complete Supplier Info (Distributed Join View)
        self.views['complete_suppliers'] = ViewDefinition(
            view_name='complete_suppliers',
            view_type=ViewType.DISTRIBUTED,
            query="""
                SELECT 
                    si.supplier_id, 
                    si.name, 
                    si.category, 
                    si.warehouse_id,
                    sc.tax_id,
                    sc.compliance_status
                FROM suppliers_info si
                LEFT JOIN suppliers_contracts sc ON si.supplier_id = sc.supplier_id
            """,
            base_tables=['suppliers_info', 'suppliers_contracts'],
            nodes=['Warehouse_EAST', 'Warehouse_WEST', 'Logistics_Hub'],
            description="Integrated view of supplier info and contract data",
            is_updatable=False
        )
        
        # View 3: Warehouse Stats (Aggregate View)
        self.views['warehouse_stats'] = ViewDefinition(
            view_name='warehouse_stats',
            view_type=ViewType.VIRTUAL,
            query="""
                SELECT 
                    warehouse_id,
                    COUNT(*) as product_count
                FROM products
                GROUP BY warehouse_id
            """,
            base_tables=['products'],
            nodes=['Warehouse_EAST', 'Warehouse_WEST'],
            description="Product count per warehouse"
        )
    
    def create_view(
        self,
        view_name: str,
        view_type: ViewType,
        query: str,
        base_tables: List[str],
        nodes: List[str],
        description: str = ""
    ) -> ViewDefinition:
        """Create a new view in the system."""
        view_def = ViewDefinition(
            view_name=view_name,
            view_type=view_type,
            query=query,
            base_tables=base_tables,
            nodes=nodes,
            description=description,
            created_at=datetime.now().isoformat()
        )
        
        self.views[view_name] = view_def
        
        if view_type == ViewType.MATERIALIZED:
            self._materialize_view(view_def)
        
        print(f"[OK] View '{view_name}' created successfully ({view_type.value})")
        return view_def
    
    def _materialize_view(self, view_def: ViewDefinition) -> None:
        """Create materialized view by storing query results."""
        print(f"\n[View Manager] Materializing view: {view_def.view_name}")
        
        # Store materialized views in Warehouse EAST
        with get_db_connection(DB_WAREHOUSE_EAST) as conn:
            cursor = conn.cursor()
            cursor.execute(f"DROP TABLE IF EXISTS mv_{view_def.view_name}")
            create_query = f"CREATE TABLE mv_{view_def.view_name} AS {view_def.query}"
            
            try:
                cursor.execute(create_query)
                view_def.last_refreshed = datetime.now().isoformat()
                print(f"[OK] Materialized view stored in Warehouse_EAST database")
            except sqlite3.Error as e:
                print(f"[FAIL] Materialization failed: {e}")
                raise
    
    def query_view(self, view_name: str, where_clause: str = "") -> List[Dict[str, Any]]:
        """Query a view (virtual or materialized)."""
        view_def = self.views.get(view_name)
        
        if not view_def:
            raise ValueError(f"View '{view_name}' not found")
        
        print(f"\n[View Manager] Querying view: {view_name} ({view_def.view_type.value})")
        
        if view_def.view_type == ViewType.MATERIALIZED:
            # Query materialized table
            with get_db_connection(DB_WAREHOUSE_EAST) as conn:
                cursor = conn.cursor()
                query = f"SELECT * FROM mv_{view_name}"
                if where_clause:
                    query += f" WHERE {where_clause}"
                
                cursor.execute(query)
                rows = cursor.fetchall()
                return [dict(row) for row in rows]
        
        elif view_def.view_type == ViewType.DISTRIBUTED:
            # Execute distributed query
            results = []
            node_dbs = []
            if 'Warehouse_EAST' in view_def.nodes:
                node_dbs.append(('Warehouse_EAST', DB_WAREHOUSE_EAST))
            if 'Warehouse_WEST' in view_def.nodes:
                node_dbs.append(('Warehouse_WEST', DB_WAREHOUSE_WEST))
            if 'Logistics_Hub' in view_def.nodes:
                node_dbs.append(('Logistics_Hub', DB_LOGISTICS_HUB))
            
            for node_name, db_path in node_dbs:
                print(f"  Querying node: {node_name}")
                try:
                    with get_db_connection(db_path) as conn:
                        cursor = conn.cursor()
                        query = view_def.query
                        if where_clause:
                            if 'WHERE' in query.upper():
                                query += f" AND {where_clause}"
                            else:
                                query += f" WHERE {where_clause}"
                        
                        cursor.execute(query)
                        rows = cursor.fetchall()
                        results.extend([dict(row) for row in rows])
                except sqlite3.Error as e:
                    print(f"  (Skipped: {e})")
            
            return results
        
        else:  # VIRTUAL
            # This is a simple implementation, for a virtual view, we just re-run
            # the distributed query logic.
            # In a real system, this logic would be more distinct.
            return self.query_view(view_name, where_clause)
    
    def list_views(self) -> None:
        """List all views in the system."""
        print("\n" + "="*70)
        print("REGISTERED VIEWS")
        print("="*70)
        
        if not self.views:
            print("No views registered.")
            return
        
        for view_name, view_def in self.views.items():
            print(f"\n[VIEW] View: {view_name}")
            print(f"   Type: {view_def.view_type.value}")
            print(f"   Description: {view_def.description}")
            print(f"   Base Tables: {', '.join(view_def.base_tables)}")
            print(f"   Nodes: {', '.join(view_def.nodes)}")
            if view_def.last_refreshed:
                print(f"   Last Refreshed: {view_def.last_refreshed}")
        
        print("="*70)
    
    def print_view_details(self, view_name: str) -> None:
        """Print detailed information about a view."""
        view_def = self.views.get(view_name)
        if not view_def:
            raise ValueError(f"View '{view_name}' not found")
        
        print("\n" + "="*70)
        print(f"VIEW DETAILS: {view_name}")
        print("="*70)
        print(f"Type: {view_def.view_type.value}")
        print(f"Description: {view_def.description}")
        print(f"\nBase Tables: {', '.join(view_def.base_tables)}")
        print(f"Nodes Involved: {', '.join(view_def.nodes)}")
        print(f"\nQuery Definition:\n{view_def.query}")
        print("="*70)


def demonstrate_view_system() -> None:
    """Demonstrate view management capabilities."""
    
    print("\n" + "="*70)
    print("VIEW MANAGEMENT DEMONSTRATION")
    print("="*70)
    
    manager = ViewManager()
    manager.list_views()
    
    print("\n\n>> Creating Materialized View: product_summary")
    manager.create_view(
        view_name='product_summary',
        view_type=ViewType.MATERIALIZED,
        query="SELECT sku, product_name, warehouse_id FROM products",
        base_tables=['products'],
        nodes=['Warehouse_EAST', 'Warehouse_WEST'],
        description="Summary view of product basic information"
    )
    
    print("\n\n>> Querying Distributed View: all_products")
    try:
        results = manager.query_view('all_products')
        print(f"Retrieved {len(results)} product records from distributed view")
    except Exception as e:
        print(f"Query result: {e}")
    
    print("\n\n>> View Details")
    manager.print_view_details('complete_suppliers')
    
    print("\n[OK] View management demonstration complete!")