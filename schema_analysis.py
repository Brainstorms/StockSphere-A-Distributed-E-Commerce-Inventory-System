from typing import List, Dict, Set, Tuple, Any
from dataclasses import dataclass
import sqlite3
from pathlib import Path


@dataclass
class FunctionalDependency:
    """Represents a functional dependency X -> Y"""
    determinant: Set[str]
    dependent: Set[str]
    
    def __str__(self) -> str:
        return f"{{{', '.join(sorted(self.determinant))}}} -> {{{', '.join(sorted(self.dependent))}}}"


@dataclass
class NormalizationReport:
    """Report on normalization status of a schema"""
    table_name: str
    is_1nf: bool
    is_2nf: bool
    is_3nf: bool
    is_bcnf: bool
    violations: List[str]
    recommendations: List[str]
    functional_dependencies: List[FunctionalDependency]


class NormalizationAnalyzer:
    """
    Analyzes database schemas for normalization forms.
    Provides recommendations for achieving higher normal forms.
    """
    
    def __init__(self):
        self.schemas: Dict[str, Dict[str, Any]] = {}
    
    def register_schema(
        self,
        table_name: str,
        columns: List[str],
        primary_key: List[str],
        functional_dependencies: List[FunctionalDependency]
    ) -> None:
        """Register a table schema for normalization analysis."""
        self.schemas[table_name] = {
            'columns': set(columns),
            'primary_key': set(primary_key),
            'fds': functional_dependencies
        }
    
    def check_1nf(self, table_name: str) -> Tuple[bool, List[str]]:
        """Check if a table is in First Normal Form (1NF)."""
        violations = []
        schema = self.schemas.get(table_name)
        
        if not schema:
            return False, ["Schema not registered"]
        
        if not schema['primary_key']:
            violations.append("No primary key defined")
        
        return len(violations) == 0, violations
    
    def check_2nf(self, table_name: str) -> Tuple[bool, List[str]]:
        """Check if a table is in Second Normal Form (2NF)."""
        is_1nf, violations_1nf = self.check_1nf(table_name)
        
        if not is_1nf:
            return False, ["Not in 1NF"] + violations_1nf
        
        violations = []
        schema = self.schemas[table_name]
        primary_key = schema['primary_key']
        
        if len(primary_key) == 1:
            return True, []
        
        for fd in schema['fds']:
            if fd.determinant.issubset(primary_key) and fd.determinant != primary_key:
                non_prime = fd.dependent - primary_key
                if non_prime:
                    violations.append(
                        f"Partial dependency: {fd} - "
                        f"{', '.join(non_prime)} depends on part of key"
                    )
        
        return len(violations) == 0, violations
    
    def check_3nf(self, table_name: str) -> Tuple[bool, List[str]]:
        """Check if a table is in Third Normal Form (3NF)."""
        is_2nf, violations_2nf = self.check_2nf(table_name)
        
        if not is_2nf:
            return False, ["Not in 2NF"] + violations_2nf
        
        violations = []
        schema = self.schemas[table_name]
        primary_key = schema['primary_key']
        
        for fd in schema['fds']:
            if not primary_key.issubset(fd.determinant):
                non_prime_det = fd.determinant - primary_key
                non_prime_dep = fd.dependent - primary_key
                
                if non_prime_det and non_prime_dep:
                    violations.append(
                        f"Transitive dependency: {fd} - "
                        f"non-key attribute determines another non-key attribute"
                    )
        
        return len(violations) == 0, violations
    
    def check_bcnf(self, table_name: str) -> Tuple[bool, List[str]]:
        """Check if a table is in Boyce-Codd Normal Form (BCNF)."""
        is_3nf, violations_3nf = self.check_3nf(table_name)
        
        if not is_3nf:
            return False, ["Not in 3NF"] + violations_3nf
        
        violations = []
        schema = self.schemas[table_name]
        primary_key = schema['primary_key']
        
        for fd in schema['fds']:
            if fd.dependent.issubset(fd.determinant):
                continue
            
            if not primary_key.issubset(fd.determinant):
                violations.append(
                    f"BCNF violation: {fd} - "
                    f"determinant is not a superkey"
                )
        
        return len(violations) == 0, violations
    
    def analyze(self, table_name: str) -> NormalizationReport:
        """Perform complete normalization analysis on a table."""
        schema = self.schemas.get(table_name)
        if not schema:
            raise ValueError(f"Schema '{table_name}' not registered")
        
        is_1nf, v1 = self.check_1nf(table_name)
        is_2nf, v2 = self.check_2nf(table_name)
        is_3nf, v3 = self.check_3nf(table_name)
        is_bcnf, vb = self.check_bcnf(table_name)
        
        violations = []
        recommendations = []
        
        if not is_1nf:
            violations.extend(v1)
            recommendations.append("Convert to 1NF: Ensure all attributes are atomic and add primary key")
        elif not is_2nf:
            violations.extend(v2)
            recommendations.append("Convert to 2NF: Remove partial dependencies by creating separate tables")
        elif not is_3nf:
            violations.extend(v3)
            recommendations.append("Convert to 3NF: Remove transitive dependencies by creating separate tables")
        elif not is_bcnf:
            violations.extend(vb)
            recommendations.append("Convert to BCNF: Decompose table so all determinants are superkeys")
        else:
            recommendations.append("Schema is in BCNF - highest normal form achieved!")
        
        return NormalizationReport(
            table_name=table_name,
            is_1nf=is_1nf,
            is_2nf=is_2nf,
            is_3nf=is_3nf,
            is_bcnf=is_bcnf,
            violations=violations,
            recommendations=recommendations,
            functional_dependencies=schema['fds']
        )
    
    def print_report(self, report: NormalizationReport) -> None:
        """Print a formatted normalization report."""
        print("\n" + "="*70)
        print(f"NORMALIZATION ANALYSIS: {report.table_name}")
        print("="*70)
        print(f"\n[+] Normal Form Status:")
        print(f"  1NF: {'[OK]' if report.is_1nf else '[FAIL]'}")
        print(f"  2NF: {'[OK]' if report.is_2nf else '[FAIL]'}")
        print(f"  3NF: {'[OK]' if report.is_3nf else '[FAIL]'}")
        print(f"  BCNF: {'[OK]' if report.is_bcnf else '[FAIL]'}")
        
        print(f"\n[+] Functional Dependencies:")
        for fd in report.functional_dependencies:
            print(f"  {fd}")
        
        if report.violations:
            print(f"\n[!] Violations Detected:")
            for v in report.violations:
                print(f"  - {v}")
        
        if report.recommendations:
            print(f"\n[>] Recommendations:")
            for r in report.recommendations:
                print(f"  - {r}")
        
        print("="*70)


def demonstrate_schema_analysis() -> None:
    """Demonstrate normalization concepts with e-commerce schemas."""
    analyzer = NormalizationAnalyzer()
    
    print("\n" + "="*70)
    print("NORMALIZATION DEMONSTRATION")
    print("="*70)
    
    # Example 1: Products table (already in BCNF)
    print("\n\n>> Example 1: Products Table (Well-Designed)")
    analyzer.register_schema(
        table_name="products",
        columns=['sku', 'product_name', 'category', 'warehouse_id'],
        primary_key=['sku'],
        functional_dependencies=[
            FunctionalDependency({'sku'}, {'product_name', 'category', 'warehouse_id'})
        ]
    )
    report = analyzer.analyze('products')
    analyzer.print_report(report)
    
    # Example 2: Unnormalized Product-Order table (violates 2NF)
    print("\n\n>> Example 2: Product-Order Table (Violates 2NF)")
    analyzer.register_schema(
        table_name="product_orders",
        columns=['product_id', 'order_id', 'product_name', 'customer_name', 'order_date'],
        primary_key=['product_id', 'order_id'],
        functional_dependencies=[
            FunctionalDependency({'product_id', 'order_id'}, {'product_name', 'customer_name', 'order_date'}),
            FunctionalDependency({'product_id'}, {'product_name'}),  # Partial dependency!
            FunctionalDependency({'order_id'}, {'customer_name', 'order_date'})  # Partial dependency!
        ]
    )
    report = analyzer.analyze('product_orders')
    analyzer.print_report(report)
    
    # Example 3: Table with transitive dependency (violates 3NF)
    print("\n\n>> Example 3: Supplier-Warehouse Table (Violates 3NF)")
    analyzer.register_schema(
        table_name="supplier_warehouse",
        columns=['supplier_id', 'warehouse_id', 'warehouse_city', 'warehouse_region'],
        primary_key=['supplier_id'],
        functional_dependencies=[
            FunctionalDependency({'supplier_id'}, {'warehouse_id', 'warehouse_city', 'warehouse_region'}),
            FunctionalDependency({'warehouse_id'}, {'warehouse_city', 'warehouse_region'})  # Transitive!
        ]
    )
    report = analyzer.analyze('supplier_warehouse')
    analyzer.print_report(report)
    
    print("\n\n[OK] Normalization demonstration complete!")
    print("="*70)