#!/usr/bin/env python3
"""
SystemRDL Lookup Table Identifier
Identifies potential lookup table structures from SystemRDL specifications
"""

import re
import json
from typing import List, Dict, Any, Optional
from dataclasses import dataclass

@dataclass
class LookupTableInfo:
    """Information about a potential lookup table"""
    name: str
    address: str
    size: int
    width: int
    access_type: str
    description: str
    fields: List[Dict[str, Any]]

class SystemRDLLookupTableIdentifier:
    """Identifies lookup tables from SystemRDL specifications"""
    
    def __init__(self):
        self.lookup_tables = []
        self.current_address = 0
        
    def parse_systemrdl(self, rdl_content: str) -> List[LookupTableInfo]:
        """Parse SystemRDL content and identify lookup tables"""
        self.lookup_tables = []
        
        # Remove comments and normalize whitespace
        cleaned_content = self._clean_rdl_content(rdl_content)
        
        # Find all register/memory blocks
        self._find_register_blocks(cleaned_content)
        self._find_memory_blocks(cleaned_content)
        self._find_array_blocks(cleaned_content)
        
        return self.lookup_tables
    
    def _clean_rdl_content(self, content: str) -> str:
        """Remove comments and normalize whitespace"""
        # Remove single-line comments
        content = re.sub(r'//.*$', '', content, flags=re.MULTILINE)
        # Remove multi-line comments
        content = re.sub(r'/\*.*?\*/', '', content, flags=re.DOTALL)
        # Normalize whitespace
        content = re.sub(r'\s+', ' ', content)
        return content
    
    def _find_register_blocks(self, content: str):
        """Find register blocks that might be lookup tables"""
        # Pattern for register blocks
        reg_pattern = r'reg\s+(\w+)\s*\{[^}]*\}'
        
        for match in re.finditer(reg_pattern, content, re.IGNORECASE):
            reg_name = match.group(1)
            reg_content = match.group(0)
            
            # Check if this looks like a lookup table
            if self._is_lookup_table_candidate(reg_content):
                table_info = self._extract_table_info(reg_name, reg_content)
                if table_info:
                    self.lookup_tables.append(table_info)
    
    def _find_memory_blocks(self, content: str):
        """Find memory blocks that might be lookup tables"""
        # Pattern for memory blocks
        mem_pattern = r'mem\s+(\w+)\s*\{[^}]*\}'
        
        for match in re.finditer(mem_pattern, content, re.IGNORECASE):
            mem_name = match.group(1)
            mem_content = match.group(0)
            
            # Memory blocks are often lookup tables
            table_info = self._extract_table_info(mem_name, mem_content)
            if table_info:
                self.lookup_tables.append(table_info)
    
    def _find_array_blocks(self, content: str):
        """Find array blocks that might be lookup tables"""
        # Pattern for array blocks
        array_pattern = r'reg\s+(\w+)\s*\[(\d+)\]\s*\{[^}]*\}'
        
        for match in re.finditer(array_pattern, content, re.IGNORECASE):
            array_name = match.group(1)
            array_size = int(match.group(2))
            array_content = match.group(0)
            
            # Arrays are often lookup tables
            table_info = self._extract_table_info(array_name, array_content, array_size)
            if table_info:
                self.lookup_tables.append(table_info)
    
    def _is_lookup_table_candidate(self, content: str) -> bool:
        """Check if a register/memory block looks like a lookup table"""
        # Keywords that suggest lookup table functionality
        lookup_keywords = [
            'lookup', 'table', 'index', 'key', 'value', 'hash',
            'lpm', 'exact', 'ternary', 'range', 'match'
        ]
        
        content_lower = content.lower()
        return any(keyword in content_lower for keyword in lookup_keywords)
    
    def _extract_table_info(self, name: str, content: str, size: int = None) -> Optional[LookupTableInfo]:
        """Extract table information from register/memory content"""
        try:
            # Extract address
            address = self._extract_address(content)
            
            # Extract size if not provided
            if size is None:
                size = self._extract_size(content)
            
            # Extract width
            width = self._extract_width(content)
            
            # Extract access type
            access_type = self._extract_access_type(content)
            
            # Extract description
            description = self._extract_description(content)
            
            # Extract fields
            fields = self._extract_fields(content)
            
            return LookupTableInfo(
                name=name,
                address=address,
                size=size,
                width=width,
                access_type=access_type,
                description=description,
                fields=fields
            )
        except Exception as e:
            print(f"Error extracting table info for {name}: {e}")
            return None
    
    def _extract_address(self, content: str) -> str:
        """Extract address from content"""
        # Look for address specification
        addr_match = re.search(r'@\s*(\w+)', content)
        if addr_match:
            return addr_match.group(1)
        
        # Look for address range
        addr_range_match = re.search(r'@\s*(\w+)\s*\.\.\s*(\w+)', content)
        if addr_range_match:
            return f"{addr_range_match.group(1)}-{addr_range_match.group(2)}"
        
        return "0x0"
    
    def _extract_size(self, content: str) -> int:
        """Extract size from content"""
        # Look for size specification
        size_match = re.search(r'size\s*=\s*(\d+)', content, re.IGNORECASE)
        if size_match:
            return int(size_match.group(1))
        
        # Look for array size
        array_match = re.search(r'\[(\d+)\]', content)
        if array_match:
            return int(array_match.group(1))
        
        return 1
    
    def _extract_width(self, content: str) -> int:
        """Extract width from content"""
        # Look for width specification
        width_match = re.search(r'width\s*=\s*(\d+)', content, re.IGNORECASE)
        if width_match:
            return int(width_match.group(1))
        
        # Default to 32 bits
        return 32
    
    def _extract_access_type(self, content: str) -> str:
        """Extract access type from content"""
        if 'read' in content.lower() and 'write' in content.lower():
            return 'read-write'
        elif 'read' in content.lower():
            return 'read-only'
        elif 'write' in content.lower():
            return 'write-only'
        else:
            return 'read-write'
    
    def _extract_description(self, content: str) -> str:
        """Extract description from content"""
        # Look for description in comments
        desc_match = re.search(r'desc\s*=\s*["\']([^"\']+)["\']', content, re.IGNORECASE)
        if desc_match:
            return desc_match.group(1)
        
        return ""
    
    def _extract_fields(self, content: str) -> List[Dict[str, Any]]:
        """Extract fields from content"""
        fields = []
        
        # Look for field definitions
        field_pattern = r'field\s+(\w+)\s*\{[^}]*\}'
        
        for match in re.finditer(field_pattern, content, re.IGNORECASE):
            field_name = match.group(1)
            field_content = match.group(0)
            
            # Extract field properties
            field_info = {
                'name': field_name,
                'width': self._extract_field_width(field_content),
                'access': self._extract_field_access(field_content),
                'description': self._extract_field_description(field_content)
            }
            fields.append(field_info)
        
        return fields
    
    def _extract_field_width(self, content: str) -> int:
        """Extract field width"""
        width_match = re.search(r'width\s*=\s*(\d+)', content, re.IGNORECASE)
        if width_match:
            return int(width_match.group(1))
        return 1
    
    def _extract_field_access(self, content: str) -> str:
        """Extract field access type"""
        if 'read' in content.lower() and 'write' in content.lower():
            return 'read-write'
        elif 'read' in content.lower():
            return 'read-only'
        elif 'write' in content.lower():
            return 'write-only'
        else:
            return 'read-write'
    
    def _extract_field_description(self, content: str) -> str:
        """Extract field description"""
        desc_match = re.search(r'desc\s*=\s*["\']([^"\']+)["\']', content, re.IGNORECASE)
        if desc_match:
            return desc_match.group(1)
        return ""
    
    def generate_report(self) -> str:
        """Generate a report of identified lookup tables"""
        report = "SystemRDL Lookup Table Analysis Report\n"
        report += "=" * 50 + "\n\n"
        
        if not self.lookup_tables:
            report += "No lookup tables identified.\n"
            return report
        
        for i, table in enumerate(self.lookup_tables, 1):
            report += f"Table {i}: {table.name}\n"
            report += f"  Address: {table.address}\n"
            report += f"  Size: {table.size} entries\n"
            report += f"  Width: {table.width} bits\n"
            report += f"  Access: {table.access_type}\n"
            if table.description:
                report += f"  Description: {table.description}\n"
            
            if table.fields:
                report += "  Fields:\n"
                for field in table.fields:
                    report += f"    - {field['name']}: {field['width']} bits, {field['access']}\n"
                    if field['description']:
                        report += f"      {field['description']}\n"
            
            report += "\n"
        
        return report

# Example usage
def main():
    """Example usage of the SystemRDL Lookup Table Identifier"""
    
    # Example SystemRDL content
    example_rdl = """
    // Example SystemRDL with lookup tables
    addrmap my_system {
        // LPM lookup table
        mem lpm_table {
            size = 1024;
            width = 64;
            access = read-write;
            desc = "Longest Prefix Match lookup table";
            
            field key {
                width = 32;
                access = read-write;
                desc = "IP address key";
            }
            
            field value {
                width = 32;
                access = read-write;
                desc = "Next hop value";
            }
        } @0x1000;
        
        // Exact match table
        reg exact_table[256] {
            field match_key {
                width = 16;
                access = read-write;
                desc = "Exact match key";
            }
            
            field result {
                width = 16;
                access = read-write;
                desc = "Match result";
            }
        } @0x2000;
        
        // Hash table
        mem hash_table {
            size = 512;
            width = 128;
            access = read-write;
            desc = "Hash table for flow lookup";
        } @0x3000;
    };
    """
    
    # Create identifier and parse
    identifier = SystemRDLLookupTableIdentifier()
    tables = identifier.parse_systemrdl(example_rdl)
    
    # Generate and print report
    report = identifier.generate_report()
    print(report)
    
    # Also output as JSON
    tables_json = []
    for table in tables:
        tables_json.append({
            'name': table.name,
            'address': table.address,
            'size': table.size,
            'width': table.width,
            'access_type': table.access_type,
            'description': table.description,
            'fields': table.fields
        })
    
    print("\nJSON Output:")
    print(json.dumps(tables_json, indent=2))

if __name__ == "__main__":
    main()