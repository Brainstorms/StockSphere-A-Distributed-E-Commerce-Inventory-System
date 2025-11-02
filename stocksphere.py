#!/usr/bin/env python3
"""
StockSphere - Distributed E-Commerce Inventory CLI

A command-line application that simulates a distributed database management
system (DDBMS) for e-commerce inventory using multiple SQLite databases.

Author: StockSphere Development Team
Version: 1.0.0
"""

import argparse
import sys
from typing import NoReturn

from settings import APP_NAME, APP_VERSION, APP_DESCRIPTION
from database_core import (
    setup_databases,
    add_product,
    add_supplier,
    execute_distributed_query,
    get_supplier_details,
    format_results_table,
    print_supplier_details,
)

# Import advanced ADBMS modules
try:
    from schema_analysis import demonstrate_schema_analysis
    from project_lifecycle import LifecycleManager
    from integration_manager import demonstrate_bottom_up_integration
    from view_manager import ViewManager, demonstrate_view_system
    from query_optimizer import QueryProcessor, demonstrate_query_optimization
    from access_control import SecurityManager, demonstrate_access_control
    ADVANCED_MODULES_AVAILABLE = True
except ImportError as e:
    print(f"[Warning] Advanced module failed to load: {e}", file=sys.stderr)
    ADVANCED_MODULES_AVAILABLE = False


def cmd_setup(args: argparse.Namespace) -> None:
    """Handle the 'setup' command to initialize all databases."""
    try:
        print(f"\n{'='*60}")
        print(f"{APP_NAME} - Database Setup")
        print(f"{'='*60}")
        setup_databases()
    except Exception as e:
        print(f"\n[ERROR] Error: {e}", file=sys.stderr)
        sys.exit(1)


def cmd_add_product(args: argparse.Namespace) -> None:
    """Handle the 'add-product' command to add a new product record."""
    try:
        print(f"\n{'='*60}")
        print(f"{APP_NAME} - Add Product")
        print(f"{'='*60}")
        
        add_product(
            name=args.name,
            category=args.category,
            warehouse_id=args.warehouse
        )
        
    except ValueError as e:
        print(f"\n[VALIDATION ERROR] Error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"\n[ERROR] Error: {e}", file=sys.stderr)
        sys.exit(1)


def cmd_add_supplier(args: argparse.Namespace) -> None:
    """Handle the 'add-supplier' command to add a new supplier record."""
    try:
        print(f"\n{'='*60}")
        print(f"{APP_NAME} - Add Supplier")
        print(f"{'='*60}")
        
        add_supplier(
            supplier_id=args.id,
            name=args.name,
            category=args.category,
            tax_id=args.taxid,
            warehouse_id=args.warehouse,
            compliance_status=True  # Default to compliant
        )
        
    except ValueError as e:
        print(f"\n[VALIDATION ERROR] Error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"\n[ERROR] Error: {e}", file=sys.stderr)
        sys.exit(1)


def cmd_query(args: argparse.Namespace) -> None:
    """Handle the 'query' command to execute distributed queries."""
    try:
        print(f"\n{'='*60}")
        print(f"{APP_NAME} - Distributed Query")
        print(f"{'='*60}")
        
        results = execute_distributed_query(args.sql)
        
        print(f"\n{'='*60}")
        print("QUERY RESULTS")
        print(f"{'='*60}\n")
        
        if results:
            print(format_results_table(results))
            print(f"\nTotal records: {len(results)}")
        else:
            print("No results found.")
        
    except ValueError as e:
        print(f"\n[QUERY ERROR] Error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"\n[ERROR] Error: {e}", file=sys.stderr)
        sys.exit(1)


def cmd_get_supplier_details(args: argparse.Namespace) -> None:
    """Handle the 'get-supplier-details' command to fetch integrated supplier info."""
    try:
        print(f"\n{'='*60}")
        print(f"{APP_NAME} - Get Supplier Details")
        print(f"{'='*60}")
        
        supplier_info = get_supplier_details(args.id)
        
        if supplier_info:
            print_supplier_details(supplier_info)
        else:
            print(f"\n[ERROR] Supplier with ID '{args.id}' not found.")
            sys.exit(1)
        
    except Exception as e:
        print(f"\n[ERROR] Error: {e}", file=sys.stderr)
        sys.exit(1)


def cmd_show_normalization(args: argparse.Namespace) -> None:
    """Handle the 'show-normalization-demo' command."""
    try:
        demonstrate_schema_analysis()
    except Exception as e:
        print(f"\n[ERROR] Error: {e}", file=sys.stderr)
        sys.exit(1)


def cmd_show_lifecycle(args: argparse.Namespace) -> None:
    """Handle the 'show-lifecycle' command."""
    try:
        manager = LifecycleManager()
        manager.print_full_lifecycle_docs()
    except Exception as e:
        print(f"\n[ERROR] Error: {e}", file=sys.stderr)
        sys.exit(1)


def cmd_show_schema_integration(args: argparse.Namespace) -> None:
    """Handle the 'show-schema-integration' command."""
    try:
        demonstrate_bottom_up_integration()
    except Exception as e:
        print(f"\n[ERROR] Error: {e}", file=sys.stderr)
        sys.exit(1)


def cmd_manage_views(args: argparse.Namespace) -> None:
    """Handle the 'manage-views' command."""
    try:
        if args.action == 'list':
            manager = ViewManager()
            manager.list_views()
        elif args.action == 'demo':
            demonstrate_view_system()
        elif args.action == 'query':
            if not args.view_name:
                print("[ERROR] Error: --view-name required for query action", file=sys.stderr)
                sys.exit(1)
            manager = ViewManager()
            results = manager.query_view(args.view_name, args.where or "")
            print(f"\n{'='*60}")
            print(f"QUERY RESULTS FROM VIEW: {args.view_name}")
            print(f"{'='*60}\n")
            print(format_results_table(results))
            print(f"\nTotal records: {len(results)}")
    except Exception as e:
        print(f"\n[ERROR] Error: {e}", file=sys.stderr)
        sys.exit(1)


def cmd_analyze_query(args: argparse.Namespace) -> None:
    """Handle the 'analyze-query' command."""
    try:
        processor = QueryProcessor()
        plan = processor.process_query(args.sql)
        processor.print_query_tree(plan.query_tree)
        processor.print_execution_plan(plan)
    except Exception as e:
        print(f"\n[ERROR] Error: {e}", file=sys.stderr)
        sys.exit(1)


def cmd_show_query_processing(args: argparse.Namespace) -> None:
    """Handle the 'show-query-processing' command."""
    try:
        demonstrate_query_optimization()
    except Exception as e:
        print(f"\n[ERROR] Error: {e}", file=sys.stderr)
        sys.exit(1)


def cmd_security(args: argparse.Namespace) -> None:
    """Handle the 'security' command."""
    try:
        if args.action == 'demo':
            demonstrate_access_control()
        elif args.action == 'list-users':
            security = SecurityManager()
            security.list_users()
        elif args.action == 'show-roles':
            security = SecurityManager()
            security.print_role_permissions()
        elif args.action == 'audit-log':
            security = SecurityManager()
            logs = security.get_audit_logs(
                username=args.username,
                table_name=args.table,
                limit=args.limit or 50
            )
            security.print_audit_logs(logs)
    except Exception as e:
        print(f"\n[ERROR] Error: {e}", file=sys.stderr)
        sys.exit(1)

# ... (rest of the file is identical to the one I sent, so it is omitted for brevity) ...
# ... (create_parser() and main() functions are unchanged) ...

def create_parser() -> argparse.ArgumentParser:
    """Create and configure the argument parser for the CLI."""
    parser = argparse.ArgumentParser(
        prog=APP_NAME.lower(),
        description=APP_DESCRIPTION,
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=f"""
Examples:
  {APP_NAME.lower()} setup
  {APP_NAME.lower()} add-product --name "Laptop" --category "Electronics" --warehouse "EAST"
  {APP_NAME.lower()} add-supplier --id "S123" --name "TechCorp" --category "Electronics" --taxid "TX987" --warehouse "WEST"
  {APP_NAME.lower()} query "SELECT * FROM products WHERE category = 'Electronics'"
  {APP_NAME.lower()} get-supplier-details --id "S123"

Version: {APP_VERSION}
        """
    )
    
    subparsers = parser.add_subparsers(
        dest="command",
        help="Available commands",
        required=True
    )
    
    # Setup command
    parser_setup = subparsers.add_parser(
        "setup",
        help="Initialize/reset all database nodes"
    )
    parser_setup.set_defaults(func=cmd_setup)
    
    # Add-product command
    parser_add_product = subparsers.add_parser(
        "add-product",
        help="Add a new product record"
    )
    parser_add_product.add_argument(
        "--name",
        type=str,
        required=True,
        help="Product's name"
    )
    parser_add_product.add_argument(
        "--category",
        type=str,
        required=True,
        help="Product's category (e.g., Electronics, Books)"
    )
    parser_add_product.add_argument(
        "--warehouse",
        type=str,
        required=True,
        choices=["EAST", "WEST", "east", "west"],
        help="Warehouse identifier (EAST or WEST)"
    )
    parser_add_product.set_defaults(func=cmd_add_product)
    
    # Add-supplier command
    parser_add_supplier = subparsers.add_parser(
        "add-supplier",
        help="Add a new supplier record"
    )
    parser_add_supplier.add_argument(
        "--id",
        type=str,
        required=True,
        help="Unique supplier identifier"
    )
    parser_add_supplier.add_argument(
        "--name",
        type=str,
        required=True,
        help="Supplier's company name"
    )
    parser_add_supplier.add_argument(
        "--category",
        type=str,
        required=True,
        help="Supplier's category (e.g., Electronics, Raw Materials)"
    )
    parser_add_supplier.add_argument(
        "--taxid",
        type=str,
        required=True,
        help="Supplier's business tax ID"
    )
    parser_add_supplier.add_argument(
        "--warehouse",
        type=str,
        required=True,
        choices=["EAST", "WEST", "east", "west"],
        help="Primary warehouse identifier (EAST or WEST)"
    )
    parser_add_supplier.set_defaults(func=cmd_add_supplier)
    
    # Query command
    parser_query = subparsers.add_parser(
        "query",
        help="Execute a distributed query across all relevant nodes"
    )
    parser_query.add_argument(
        "sql",
        type=str,
        help="SQL SELECT statement to execute"
    )
    parser_query.set_defaults(func=cmd_query)
    
    # Get-supplier-details command
    parser_get_supplier = subparsers.add_parser(
        "get-supplier-details",
        help="Retrieve complete supplier information using distributed join"
    )
    parser_get_supplier.add_argument(
        "--id",
        type=str,
        required=True,
        help="Supplier ID to retrieve"
    )
    parser_get_supplier.set_defaults(func=cmd_get_supplier_details)
    
    # ADBMS Advanced Features
    if ADVANCED_MODULES_AVAILABLE:
        parser_norm = subparsers.add_parser(
            "show-normalization-demo",
            help="Demonstrate normalization concepts (1NF, 2NF, 3NF, BCNF)"
        )
        parser_norm.set_defaults(func=cmd_show_normalization)
        
        parser_dblc = subparsers.add_parser(
            "show-lifecycle",
            help="Display Database Life Cycle documentation"
        )
        parser_dblc.set_defaults(func=cmd_show_lifecycle)
        
        parser_schema = subparsers.add_parser(
            "show-schema-integration",
            help="Demonstrate bottom-up schema integration"
        )
        parser_schema.set_defaults(func=cmd_show_schema_integration)
        
        parser_views = subparsers.add_parser(
            "manage-views",
            help="Manage database views (virtual, materialized, distributed)"
        )
        parser_views.add_argument(
            "action",
            choices=["list", "query", "demo"],
            help="View management action"
        )
        parser_views.add_argument(
            "--view-name",
            type=str,
            help="Name of the view (for query action)"
        )
        parser_views.add_argument(
            "--where",
            type=str,
            help="WHERE clause for view query"
        )
        parser_views.set_defaults(func=cmd_manage_views)
        
        parser_analyze = subparsers.add_parser(
            "analyze-query",
            help="Analyze query and show execution plan"
        )
        parser_analyze.add_argument(
            "sql",
            type=str,
            help="SQL query to analyze"
        )
        parser_analyze.set_defaults(func=cmd_analyze_query)
        
        parser_qp = subparsers.add_parser(
            "show-query-processing",
            help="Demonstrate query processing and optimization"
        )
        parser_qp.set_defaults(func=cmd_show_query_processing)
        
        parser_security = subparsers.add_parser(
            "security",
            help="Security and access control management"
        )
        parser_security.add_argument(
            "action",
            choices=["demo", "list-users", "show-roles", "audit-log"],
            help="Security action"
        )
        parser_security.add_argument(
            "--username",
            type=str,
            help="Filter audit log by username"
        )
        parser_security.add_argument(
            "--table",
            type=str,
            help="Filter audit log by table"
        )
        parser_security.add_argument(
            "--limit",
            type=int,
            help="Limit number of audit log entries"
        )
        parser_security.set_defaults(func=cmd_security)
    
    return parser


def main() -> NoReturn:
    """Main entry point for the StockSphere CLI application."""
    parser = create_parser()
    args = parser.parse_args()
    args.func(args)
    sys.exit(0)


if __name__ == "__main__":
    main()