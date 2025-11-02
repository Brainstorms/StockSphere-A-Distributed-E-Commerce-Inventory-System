"""
Comprehensive Test Suite for StockSphere ADBMS

This script tests all major features and ADBMS concepts implemented
in the StockSphere system.
"""

import subprocess
import sys
from typing import List, Tuple


def run_command(cmd: List[str], description: str) -> Tuple[bool, str]:
    """Run a command and return result."""
    print(f"\n{'='*70}")
    print(f"TEST: {description}")
    print(f"{'='*70}")
    print(f"Command: {' '.join(cmd)}\n")
    
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=30,
            encoding='utf-8' # Force UTF-8 encoding for output
        )
        
        if result.stdout:
            print(result.stdout)
        if result.stderr and result.returncode != 0:
            print(f"ERROR:\n{result.stderr}")
        
        success = result.returncode == 0
        status = "[PASS]" if success else "[FAIL]"
        print(f"\nResult: {status}")
        
        return success, result.stdout
        
    except Exception as e:
        print(f"[EXCEPTION] {e}")
        return False, ""


def main():
    """Run comprehensive test suite."""
    
    print("="*70)
    print("StockSphere ADBMS - COMPREHENSIVE TEST SUITE")
    print("="*70)
    print("\nThis test suite validates all ADBMS concepts implemented.")
    
    tests_passed = 0
    tests_failed = 0
    
    # Test 1: Database Setup
    success, _ = run_command(
        ["python", "stocksphere.py", "setup"],
        "Database Setup (DBLC Phase 7)"
    )
    if success: tests_passed += 1; 
    else: tests_failed += 1
    
    # Test 2: Add Product (Horizontal Fragmentation)
    success, _ = run_command(
        ["python", "stocksphere.py", "add-product", 
         "--name", "Test Product EAST", 
         "--category", "Testing", 
         "--warehouse", "EAST"],
        "Add Product - Horizontal Fragmentation (Node EAST)"
    )
    if success: tests_passed += 1; 
    else: tests_failed += 1
    
    # Test 3: Add Product to Warehouse WEST
    success, _ = run_command(
        ["python", "stocksphere.py", "add-product", 
         "--name", "Test Product WEST", 
         "--category", "Testing", 
         "--warehouse", "WEST"],
        "Add Product - Node WEST"
    )
    if success: tests_passed += 1; 
    else: tests_failed += 1
    
    # Test 4: Add Supplier (Vertical Fragmentation + Distributed Transaction)
    success, _ = run_command(
        ["python", "stocksphere.py", "add-supplier",
         "--id", "STEST01",
         "--name", "Test Supplier Inc.",
         "--category", "Electronics",
         "--taxid", "TXTEST001",
         "--warehouse", "EAST"],
        "Add Supplier - Vertical Fragmentation & Distributed Transaction"
    )
    if success: tests_passed += 1; 
    else: tests_failed += 1
    
    # Test 5: Distributed Query (UNION)
    success, _ = run_command(
        ["python", "stocksphere.py", "query", 
         "SELECT * FROM products"],
        "Distributed Query with UNION (products)"
    )
    if success: tests_passed += 1; 
    else: tests_failed += 1
    
    # Test 6: Query with Selection
    success, _ = run_command(
        ["python", "stocksphere.py", "query", 
         "SELECT * FROM products WHERE warehouse_id = 'EAST'"],
        "Distributed Query with Selection (Relational Algebra)"
    )
    if success: tests_passed += 1; 
    else: tests_failed += 1
    
    # Test 7: Distributed Join
    success, _ = run_command(
        ["python", "stocksphere.py", "get-supplier-details", 
         "--id", "STEST01"],
        "Distributed Join (Schema Integration)"
    )
    if success: tests_passed += 1; 
    else: tests_failed += 1
    
    # Test 8: Normalization Analysis
    success, _ = run_command(
        ["python", "stocksphere.py", "show-normalization-demo"],
        "Normalization (1NF, 2NF, 3NF, BCNF)"
    )
    if success: tests_passed += 1; 
    else: tests_failed += 1
    
    # Test 9: Schema Integration (Bottom-up Design)
    success, _ = run_command(
        ["python", "stocksphere.py", "show-schema-integration"],
        "Bottom-up Design (Schema Matching, Integration, Mapping)"
    )
    if success: tests_passed += 1; 
    else: tests_failed += 1
    
    # Test 10: View Management
    success, _ = run_command(
        ["python", "stocksphere.py", "manage-views", "list"],
        "View Management (Virtual, Materialized, Distributed)"
    )
    if success: tests_passed += 1; 
    else: tests_failed += 1
    
    # Test 11: Query Processing & Optimization
    success, _ = run_command(
        ["python", "stocksphere.py", "analyze-query",
         "SELECT product_name FROM products WHERE warehouse_id = 'EAST'"],
        "Query Processing (Relational Algebra, Optimization, Execution Plan)"
    )
    if success: tests_passed += 1; 
    else: tests_failed += 1
    
    # Test 12: Security - List Users
    success, _ = run_command(
        ["python", "stocksphere.py", "security", "list-users"],
        "Security - User Management (Authentication)"
    )
    if success: tests_passed += 1; 
    else: tests_failed += 1
    
    # Test 13: Security - RBAC
    success, _ = run_command(
        ["python", "stocksphere.py", "security", "show-roles"],
        "Security - Role-Based Access Control (Authorization)"
    )
    if success: tests_passed += 1; 
    else: tests_failed += 1
    
    # Test 14: Security - Audit Log
    success, _ = run_command(
        ["python", "stocksphere.py", "security", "audit-log", "--limit", "10"],
        "Security - Audit Logging"
    )
    if success: tests_passed += 1; 
    else: tests_failed += 1
    
    # Final Summary
    print("\n" + "="*70)
    print("TEST SUITE SUMMARY")
    print("="*70)
    print(f"Total Tests: {tests_passed + tests_failed}")
    print(f"Passed: {tests_passed} [OK]")
    print(f"Failed: {tests_failed} [FAIL]")
    print("="*70)
    
    return 0 if tests_failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())