# StockSphere ADBMS - Quick Reference Guide

## Command Quick Reference

### Basic Operations
```bash
# Initialize databases
python stocksphere.py setup

# Add product (horizontal fragmentation)
python stocksphere.py add-product --name "NAME" --category "CATEGORY" --warehouse "EAST|WEST"

# Add supplier (vertical fragmentation + distributed transaction)
python stocksphere.py add-supplier --id "SID" --name "NAME" --category "CATEGORY" --taxid "TAXID" --warehouse "EAST|WEST"

# Query (distributed with UNION)
python stocksphere.py query "SELECT * FROM products"

# Distributed join
python stocksphere.py get-supplier-details --id "SUPPLIER_ID"