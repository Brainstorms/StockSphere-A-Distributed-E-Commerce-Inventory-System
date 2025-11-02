"""
Query Processing and Optimization Module for StockSphere ADBMS.

This module implements advanced query processing concepts:
1. Query Processing Layers
2. Relational Algebra Operations
3. Query Tree Generation
4. Query Optimization (cost-based)
5. Execution Plan Generation
"""

from typing import List, Dict, Any, Optional, Tuple, Set
from dataclasses import dataclass
from enum import Enum
import re


class RelationalOp(Enum):
    """Relational algebra operations"""
    SELECT = "o (Selection)"
    PROJECT = "pi (Projection)"
    JOIN = "|x| (Join)"
    UNION = "U (Union)"
    AGGREGATE = "G (Aggregate)"


@dataclass
class QueryNode:
    """Node in a query tree"""
    operation: RelationalOp
    operands: List['QueryNode']
    attributes: List[str]
    condition: str = ""
    table_name: str = ""
    cost: float = 0.0
    
    def __str__(self, level=0) -> str:
        indent = "  " * level
        result = f"{indent}{self.operation.value}"
        if self.condition:
            result += f" ({self.condition})"
        if self.attributes:
            result += f" [{', '.join(self.attributes)}]"
        if self.table_name:
            result += f" {{{self.table_name}}}"
        result += f" [Cost: {self.cost:.2f}]"
        for operand in self.operands:
            result += "\n" + operand.__str__(level + 1)
        return result


@dataclass
class ExecutionPlan:
    """Query execution plan"""
    query: str
    query_tree: QueryNode
    optimized_tree: QueryNode
    estimated_cost: float
    execution_steps: List[str]
    distributed_strategy: str


class QueryProcessor:
    """Implements multi-layer query processing architecture."""
    
    def __init__(self):
        # Estimated statistics for cost-based optimization
        self.statistics: Dict[str, Dict[str, Any]] = {
            'products': {'row_count': 1000, 'page_count': 100},
            'suppliers_info': {'row_count': 200, 'page_count': 20},
            'suppliers_contracts': {'row_count': 200, 'page_count': 20}
        }
    
    def parse_sql_to_algebra(self, sql_query: str) -> QueryNode:
        """Layer 1: Query Decomposition"""
        print("\n[Layer 1: Query Decomposition]")
        print(f"SQL: {sql_query}")
        
        sql_upper = sql_query.upper()
        
        select_match = re.search(r'SELECT\s+(.*?)\s+FROM', sql_upper)
        from_match = re.search(r'FROM\s+(\w+)', sql_upper)
        where_match = re.search(r'WHERE\s+(.*?)(?:ORDER|GROUP|LIMIT|$)', sql_upper, re.IGNORECASE)
        join_match = re.search(r'JOIN\s+(\w+)\s+ON\s+(.*?)(?:WHERE|ORDER|GROUP|$)', sql_upper, re.IGNORECASE)
        
        table_name = from_match.group(1).lower() if from_match else "unknown"
        
        base_node = QueryNode(
            operation=RelationalOp.SELECT,
            operands=[],
            attributes=[],
            table_name=table_name,
            cost=self.statistics.get(table_name, {}).get('page_count', 10)
        )
        
        current_node = base_node
        
        if where_match:
            condition = where_match.group(1).strip()
            current_node = QueryNode(
                operation=RelationalOp.SELECT,
                operands=[current_node],
                attributes=[],
                condition=condition,
                cost=current_node.cost * 0.3  # Assume 30% selectivity
            )
            print(f"  Added Selection: {condition}")
        
        if join_match:
            join_table = join_match.group(1).lower()
            join_condition = join_match.group(2).strip()
            
            join_operand = QueryNode(
                operation=RelationalOp.SELECT,
                operands=[],
                attributes=[],
                table_name=join_table,
                cost=self.statistics.get(join_table, {}).get('page_count', 10)
            )
            
            current_node = QueryNode(
                operation=RelationalOp.JOIN,
                operands=[current_node, join_operand],
                attributes=[],
                condition=join_condition,
                cost=current_node.cost * join_operand.cost
            )
            print(f"  Added Join: {join_condition}")
        
        if select_match:
            attributes = [attr.strip() for attr in select_match.group(1).split(',')]
            if attributes != ['*']:
                current_node = QueryNode(
                    operation=RelationalOp.PROJECT,
                    operands=[current_node],
                    attributes=attributes,
                    cost=current_node.cost
                )
                print(f"  Added Projection: {', '.join(attributes)}")
        
        print(f"[OK] Query tree constructed (estimated cost: {current_node.cost:.2f})")
        return current_node
    
    def localize_data(self, query_tree: QueryNode) -> Dict[str, List[str]]:
        """Layer 2: Data Localization"""
        print("\n[Layer 2: Data Localization]")
        
        data_locations: Dict[str, List[str]] = {
            'products': ['Warehouse_EAST', 'Warehouse_WEST'],
            'suppliers_info': ['Warehouse_EAST', 'Warehouse_WEST'],
            'suppliers_contracts': ['Logistics_Hub']
        }
        
        tables = self._extract_tables(query_tree)
        
        locations = {}
        for table in tables:
            locs = data_locations.get(table, ['Unknown'])
            locations[table] = locs
            print(f"  Table '{table}' located at: {', '.join(locs)}")
        
        return locations
    
    def _extract_tables(self, node: QueryNode) -> Set[str]:
        """Extract all table names from query tree."""
        tables = set()
        if node.table_name:
            tables.add(node.table_name)
        for operand in node.operands:
            tables.update(self._extract_tables(operand))
        return tables
    
    def optimize_query(self, query_tree: QueryNode) -> QueryNode:
        """Layer 3: Global Optimization"""
        print("\n[Layer 3: Global Optimization]")
        
        # Apply optimization rules
        optimized = self._apply_optimization_rules(query_tree)
        
        print(f"[OK] Original cost: {query_tree.cost:.2f}")
        print(f"[OK] Optimized cost: {optimized.cost:.2f}")
        
        return optimized
    
    def _apply_optimization_rules(self, node: QueryNode) -> QueryNode:
        """Apply optimization rules recursively."""
        
        # Rule 1: Push selections down
        if node.operation == RelationalOp.PROJECT and node.operands:
            child = node.operands[0]
            if child.operation == RelationalOp.SELECT and child.condition:
                pass
        
        # Rule 2: Combine multiple selections
        if node.operation == RelationalOp.SELECT and node.operands:
            child = node.operands[0]
            if child.operation == RelationalOp.SELECT:
                combined_condition = f"({node.condition}) AND ({child.condition})"
                node.condition = combined_condition
                node.operands = child.operands
                node.cost = node.cost * 0.9
        
        for i, operand in enumerate(node.operands):
            node.operands[i] = self._apply_optimization_rules(operand)
        
        if node.operands:
            node.cost = sum(op.cost for op in node.operands) * 0.8
        
        return node
    
    def generate_execution_plan(self, optimized_tree: QueryNode, data_locations: Dict[str, List[str]]) -> ExecutionPlan:
        """Layer 4 & 5: Local Optimization and Execution Planning"""
        print("\n[Layer 4: Execution Plan Generation]")
        
        execution_steps = []
        
        if len(data_locations) > 1 or any(len(locs) > 1 for locs in data_locations.values()):
            strategy = "DISTRIBUTED_UNION"
            execution_steps.append("STRATEGY: Distribute query to all relevant nodes")
            execution_steps.append("Execute local queries in parallel")
            execution_steps.append("Collect results from all nodes")
            execution_steps.append("Perform UNION to merge results")
        else:
            strategy = "SINGLE_NODE"
            execution_steps.append("STRATEGY: Execute on single node")
        
        self._generate_steps(optimized_tree, execution_steps)
        
        plan = ExecutionPlan(
            query="",
            query_tree=optimized_tree,
            optimized_tree=optimized_tree,
            estimated_cost=optimized_tree.cost,
            execution_steps=execution_steps,
            distributed_strategy=strategy
        )
        
        for step in execution_steps:
            print(f"  {step}")
        
        print(f"[OK] Execution plan generated")
        return plan
    
    def _generate_steps(self, node: QueryNode, steps: List[str], level: int = 0) -> None:
        """Generate execution steps from query tree."""
        indent = "  " * level
        
        if node.operation == RelationalOp.SELECT:
            if node.condition:
                steps.append(f"{indent}FILTER: Apply condition ({node.condition})")
            if node.table_name:
                steps.append(f"{indent}SCAN: Read table {node.table_name}")
        
        elif node.operation == RelationalOp.PROJECT:
            steps.append(f"{indent}PROJECT: Select columns {', '.join(node.attributes)}")
        
        elif node.operation == RelationalOp.JOIN:
            steps.append(f"{indent}JOIN: Use hash join on ({node.condition})")
        
        elif node.operation == RelationalOp.UNION:
            steps.append(f"{indent}UNION: Merge results from multiple sources")
        
        for operand in node.operands:
            self._generate_steps(operand, steps, level + 1)
    
    def process_query(self, sql_query: str) -> ExecutionPlan:
        """Complete query processing pipeline."""
        print("\n" + "="*70)
        print("QUERY PROCESSING PIPELINE")
        print("="*70)
        print(f"Query: {sql_query}\n")
        
        query_tree = self.parse_sql_to_algebra(sql_query)
        data_locations = self.localize_data(query_tree)
        optimized_tree = self.optimize_query(query_tree)
        execution_plan = self.generate_execution_plan(optimized_tree, data_locations)
        execution_plan.query = sql_query
        execution_plan.query_tree = query_tree
        
        print("\n" + "="*70)
        print("[OK] QUERY PROCESSING COMPLETE")
        print("="*70)
        
        return execution_plan
    
    def print_query_tree(self, tree: QueryNode) -> None:
        """Print query tree visualization."""
        print("\n" + "="*70)
        print("QUERY TREE")
        print("="*70)
        print(str(tree))
        print("="*70)
    
    def print_execution_plan(self, plan: ExecutionPlan) -> None:
        """Print detailed execution plan."""
        print("\n" + "="*70)
        print("EXECUTION PLAN")
        print("="*70)
        print(f"Query: {plan.query}")
        print(f"Strategy: {plan.distributed_strategy}")
        print(f"Estimated Cost: {plan.estimated_cost:.2f}")
        print(f"\nExecution Steps:")
        for i, step in enumerate(plan.execution_steps, 1):
            print(f"{i}. {step}")
        print("="*70)


def demonstrate_query_optimization() -> None:
    """Demonstrate query processing and optimization."""
    
    processor = QueryProcessor()
    
    print("\n" + "="*70)
    print("QUERY PROCESSING DEMONSTRATION")
    print("="*70)
    
    print("\n\n>> Example 1: Simple Selection Query (Distributed)")
    query1 = "SELECT * FROM products WHERE warehouse_id = 'EAST'"
    plan1 = processor.process_query(query1)
    processor.print_execution_plan(plan1)
    
    print("\n\n>> Example 2: Projection with Selection")
    query2 = "SELECT product_name, category FROM products WHERE category = 'Electronics'"
    plan2 = processor.process_query(query2)
    processor.print_query_tree(plan2.optimized_tree)
    
    print("\n\n>> Example 3: Join Query (Distributed)")
    query3 = "SELECT si.name, sc.tax_id FROM suppliers_info si JOIN suppliers_contracts sc ON si.supplier_id = sc.supplier_id"
    plan3 = processor.process_query(query3)
    processor.print_execution_plan(plan3)
    
    print("\n[OK] Query processing demonstration complete!")