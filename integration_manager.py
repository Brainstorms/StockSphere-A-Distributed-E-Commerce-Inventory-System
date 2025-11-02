"""
Schema Integration Module for StockSphere ADBMS.

This module implements the Bottom-up Design Approach for distributed databases:
1. Schema Matching - Identify correspondences between schemas
2. Schema Integration - Merge schemas into global schema
3. Schema Mapping - Define transformations between local and global schemas
4. Data Cleaning - Resolve inconsistencies and conflicts
"""

from typing import List, Dict, Set, Any, Tuple, Optional
from dataclasses import dataclass, field
from enum import Enum
import difflib


class ConflictType(Enum):
    """Types of schema conflicts"""
    NAMING = "Naming Conflict"
    STRUCTURAL = "Structural Conflict"
    SEMANTIC = "Semantic Conflict"
    DATA_TYPE = "Data Type Conflict"
    CONSTRAINT = "Constraint Conflict"


class MatchType(Enum):
    """Types of schema matches"""
    EXACT = "Exact Match"
    SYNONYM = "Synonym Match"
    PARTIAL = "Partial Match"


@dataclass
class SchemaElement:
    """Represents a schema element (table/attribute)"""
    name: str
    data_type: Optional[str] = None
    constraints: List[str] = field(default_factory=list)
    source: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class SchemaMatch:
    """Represents a match between schema elements"""
    element1: SchemaElement
    element2: SchemaElement
    match_type: MatchType
    confidence: float
    mapping_rule: str


@dataclass
class SchemaConflict:
    """Represents a conflict between schemas"""
    conflict_type: ConflictType
    elements: List[SchemaElement]
    description: str
    resolution: str = ""


@dataclass
class GlobalSchema:
    """Integrated global schema"""
    tables: Dict[str, List[SchemaElement]]
    mappings: List[SchemaMatch]
    conflicts_resolved: List[SchemaConflict]


class SchemaIntegrator:
    """Implements bottom-up schema integration for heterogeneous DDBMS."""
    
    def __init__(self):
        self.local_schemas: Dict[str, Dict[str, List[SchemaElement]]] = {}
        self.matches: List[SchemaMatch] = []
        self.conflicts: List[SchemaConflict] = []
        self.global_schema: Optional[GlobalSchema] = None
        
        self.synonyms = {
            'product': ['product', 'item', 'good', 'inventory', 'stock'],
            'supplier': ['supplier', 'vendor', 'manufacturer', 'distributor'],
            'warehouse': ['warehouse', 'depot', 'fulfillment_center', 'facility', 'storage'],
            'id': ['id', 'identifier', 'code', 'number', 'sku'],
            'name': ['name', 'full_name', 'title', 'description', 'desc'],
            'category': ['category', 'type', 'class', 'classification'],
            'tax_id': ['tax_id', 'vat_id', 'business_number']
        }
    
    def register_local_schema(
        self,
        source_name: str,
        tables: Dict[str, List[SchemaElement]]
    ) -> None:
        """Register a local schema from a data source."""
        self.local_schemas[source_name] = tables
        print(f"[OK] Registered local schema from: {source_name}")
    
    def schema_matching(self) -> List[SchemaMatch]:
        """Step 1: Schema Matching"""
        print("\n" + "="*70)
        print("STEP 1: SCHEMA MATCHING")
        print("="*70)
        
        matches = []
        sources = list(self.local_schemas.keys())
        
        for i in range(len(sources)):
            for j in range(i + 1, len(sources)):
                source1, source2 = sources[i], sources[j]
                schema1, schema2 = self.local_schemas[source1], self.local_schemas[source2]
                
                print(f"\nMatching schemas: {source1} <-> {source2}")
                
                for table1_name, attrs1 in schema1.items():
                    for table2_name, attrs2 in schema2.items():
                        table_match = self._match_names(table1_name, table2_name)
                        
                        if table_match[0] >= 0.7:
                            print(f"  Table match: {table1_name} ~ {table2_name} ({table_match[1].value})")
                            for attr1 in attrs1:
                                for attr2 in attrs2:
                                    attr_match = self._match_attributes(attr1, attr2)
                                    if attr_match:
                                        matches.append(attr_match)
                                        print(f"    Attribute match: {attr1.name} ~ {attr2.name} "
                                              f"({attr_match.match_type.value}, {attr_match.confidence:.2f})")
        
        self.matches = matches
        print(f"\n[OK] Found {len(matches)} schema matches")
        return matches
    
    def _match_names(self, name1: str, name2: str) -> Tuple[float, MatchType]:
        """Match two names."""
        name1_lower = name1.lower().replace('_', '')
        name2_lower = name2.lower().replace('_', '')
        
        if name1_lower == name2_lower:
            return (1.0, MatchType.EXACT)
        
        for syn_group in self.synonyms.values():
            if name1_lower in syn_group and name2_lower in syn_group:
                return (0.95, MatchType.SYNONYM)
        
        similarity = difflib.SequenceMatcher(None, name1_lower, name2_lower).ratio()
        
        if similarity >= 0.8:
            return (similarity, MatchType.PARTIAL)
        
        return (similarity, MatchType.PARTIAL)
    
    def _match_attributes(
        self,
        attr1: SchemaElement,
        attr2: SchemaElement
    ) -> Optional[SchemaMatch]:
        """Match two attributes."""
        confidence, match_type = self._match_names(attr1.name, attr2.name)
        
        if attr1.data_type and attr2.data_type:
            if attr1.data_type.upper() == attr2.data_type.upper():
                confidence = min(1.0, confidence + 0.1)
        
        if confidence >= 0.7:
            mapping_rule = f"MAP {attr1.source}.{attr1.name} TO {attr2.source}.{attr2.name}"
            return SchemaMatch(
                element1=attr1,
                element2=attr2,
                match_type=match_type,
                confidence=confidence,
                mapping_rule=mapping_rule
            )
        return None
    
    def conflict_detection(self) -> List[SchemaConflict]:
        """Step 2: Conflict Detection"""
        print("\n" + "="*70)
        print("STEP 2: CONFLICT DETECTION")
        print("="*70)
        
        conflicts = []
        
        for match in self.matches:
            if match.element1.data_type and match.element2.data_type:
                if match.element1.data_type.upper() != match.element2.data_type.upper():
                    conflict = SchemaConflict(
                        conflict_type=ConflictType.DATA_TYPE,
                        elements=[match.element1, match.element2],
                        description=f"Data type mismatch: {match.element1.data_type} vs {match.element2.data_type}",
                        resolution="Convert to common type: TEXT"
                    )
                    conflicts.append(conflict)
                    print(f"  [!] {conflict.conflict_type.value}: {match.element1.name}")
        
        self.conflicts = conflicts
        print(f"\n[OK] Detected {len(conflicts)} conflicts")
        return conflicts
    
    def conflict_resolution(self) -> None:
        """Step 3: Conflict Resolution"""
        print("\n" + "="*70)
        print("STEP 3: CONFLICT RESOLUTION")
        print("="*70)
        
        for conflict in self.conflicts:
            print(f"\n  Resolving: {conflict.conflict_type.value}")
            print(f"  Description: {conflict.description}")
            print(f"  Resolution: {conflict.resolution}")
        
        print(f"\n[OK] Resolved {len(self.conflicts)} conflicts")
    
    def schema_integration(self) -> GlobalSchema:
        """Step 4: Schema Integration"""
        print("\n" + "="*70)
        print("STEP 4: SCHEMA INTEGRATION")
        print("="*70)
        
        global_tables: Dict[str, List[SchemaElement]] = {}
        processed_elements: Set[str] = set()
        
        for match in self.matches:
            elem1, elem2 = match.element1, match.element2
            elem_key = f"{elem1.source}_{elem1.name}_{elem2.source}_{elem2.name}"
            
            if elem_key in processed_elements:
                continue
            
            common_name = elem1.name if len(elem1.name) <= len(elem2.name) else elem2.name
            common_type = elem1.data_type or elem2.data_type
            common_constraints = list(set(elem1.constraints + elem2.constraints))
            
            unified_element = SchemaElement(
                name=common_name,
                data_type=common_type,
                constraints=common_constraints,
                source="GLOBAL",
                metadata={'sources': [elem1.source, elem2.source]}
            )
            
            table_name = "unified_products" if 'product' in self.synonyms and common_name in self.synonyms['product'] else "unified_suppliers"
            if table_name not in global_tables:
                global_tables[table_name] = []
            
            global_tables[table_name].append(unified_element)
            processed_elements.add(elem_key)
            print(f"  Integrated: {common_name} from {elem1.source} + {elem2.source}")
        
        self.global_schema = GlobalSchema(
            tables=global_tables,
            mappings=self.matches,
            conflicts_resolved=self.conflicts
        )
        
        print(f"\n[OK] Created global schema with {len(global_tables)} tables")
        return self.global_schema
    
    def schema_mapping(self) -> Dict[str, str]:
        """Step 5: Schema Mapping"""
        print("\n" + "="*70)
        print("STEP 5: SCHEMA MAPPING")
        print("="*70)
        
        mappings = {}
        for match in self.matches:
            mappings[match.mapping_rule] = 'DIRECT'
            print(f"  {match.mapping_rule}")
        
        print(f"\n[OK] Defined {len(mappings)} mapping rules")
        return mappings
    
    def perform_bottom_up_integration(self) -> GlobalSchema:
        """Execute complete bottom-up schema integration process."""
        print("\n" + "="*70)
        print("BOTTOM-UP SCHEMA INTEGRATION PROCESS")
        print("="*70)
        self.schema_matching()
        self.conflict_detection()
        self.conflict_resolution()
        global_schema = self.schema_integration()
        self.schema_mapping()
        print("\n" + "="*70)
        print("[OK] BOTTOM-UP INTEGRATION COMPLETE")
        print("="*70)
        return global_schema


def demonstrate_bottom_up_integration() -> None:
    """Demonstrate bottom-up schema integration with e-commerce schemas."""
    
    integrator = SchemaIntegrator()
    
    # Register Warehouse EAST schema
    warehouse_east_schema = {
        'products': [
            SchemaElement('sku', 'TEXT', ['PRIMARY KEY'], 'Warehouse_EAST'),
            SchemaElement('product_name', 'TEXT', ['NOT NULL'], 'Warehouse_EAST'),
            SchemaElement('category', 'TEXT', [], 'Warehouse_EAST'),
        ],
        'suppliers': [
            SchemaElement('supplier_id', 'TEXT', ['PRIMARY KEY'], 'Warehouse_EAST'),
            SchemaElement('name', 'TEXT', ['NOT NULL'], 'Warehouse_EAST'),
        ]
    }
    
    # Register Warehouse WEST schema (slightly different)
    warehouse_west_schema = {
        'inventory': [
            SchemaElement('item_id', 'VARCHAR', ['PRIMARY KEY'], 'Warehouse_WEST'),
            SchemaElement('item_desc', 'VARCHAR', ['NOT NULL'], 'Warehouse_WEST'),
            SchemaElement('product_type', 'VARCHAR', [], 'Warehouse_WEST'),
        ],
        'vendors': [
            SchemaElement('vendor_id', 'VARCHAR', ['PRIMARY KEY'], 'Warehouse_WEST'),
            SchemaElement('vendor_name', 'VARCHAR', ['NOT NULL'], 'Warehouse_WEST'),
        ]
    }
    
    integrator.register_local_schema('Warehouse_EAST', warehouse_east_schema)
    integrator.register_local_schema('Warehouse_WEST', warehouse_west_schema)
    
    # Perform bottom-up integration
    global_schema = integrator.perform_bottom_up_integration()
    
    print("\n" + "="*70)
    print("INTEGRATION SUMMARY")
    print("="*70)
    print(f"Local Schemas: {len(integrator.local_schemas)}")
    print(f"Schema Matches: {len(integrator.matches)}")
    print(f"Conflicts Detected: {len(integrator.conflicts)}")
    print(f"Global Tables: {len(global_schema.tables)}")
    print("="*70)