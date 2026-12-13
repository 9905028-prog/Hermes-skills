#!/usr/bin/env python3
"""
Parse Tencent Finance (腾讯财经) quote data.

Format: v_sh000001="1~上证指数~000001~4108.08~4091.89~..."
Fields are separated by '~', values are at specific indices.

Usage:
    python parse_tencent_quotes.py "v_sh000001=...;v_sz399001=..."
"""

import re
import json
import sys

# Field mapping for Tencent Finance quotes
# Based on observed data structure
FIELD_MAP = {
    1: "name",
    2: "code", 
    3: "current",
    4: "previous_close",
    5: "open",
    6: "high",
    7: "low",
    8: "volume",
    9: "turnover",
    10: "change_pct",
    11: "change_amount",
    # ... more fields as needed
}

def parse_quote(text):
    """Parse a single quote string like v_sh000001="1~上证指数~000001~4108.08~..." """
    match = re.search(r'v_(\w+)="([^"]+)"', text)
    if not match:
        return None
    
    code, data = match.groups()
    fields = data.split('~')
    
    result = {"code": code, "raw_fields": len(fields)}
    
    # Map known fields
    if len(fields) > 1:
        result["name"] = fields[1]
    if len(fields) > 2:
        result["exchange_code"] = fields[2]
    if len(fields) > 3:
        try:
            result["current"] = float(fields[3])
        except ValueError:
            result["current"] = fields[3]
    if len(fields) > 4:
        try:
            result["previous_close"] = float(fields[4])
        except ValueError:
            result["previous_close"] = fields[4]
    if len(fields) > 5:
        try:
            result["open"] = float(fields[5])
        except ValueError:
            result["open"] = fields[5]
    if len(fields) > 6:
        try:
            result["high"] = float(fields[6])
        except ValueError:
            result["high"] = fields[6]
    if len(fields) > 7:
        try:
            result["low"] = float(fields[7])
        except ValueError:
            result["low"] = fields[7]
    if len(fields) > 8:
        try:
            result["volume"] = int(fields[8])
        except ValueError:
            result["volume"] = fields[8]
    
    # Calculate change
    if "current" in result and "previous_close" in result:
        try:
            result["change"] = result["current"] - result["previous_close"]
            result["change_pct"] = (result["change"] / result["previous_close"]) * 100
        except (TypeError, ZeroDivisionError):
            pass
    
    return result

def parse_all(text):
    """Parse multiple quotes from a single response string."""
    quotes = []
    # Split by semicolon and parse each
    for part in text.split(';'):
        part = part.strip()
        if part:
            quote = parse_quote(part)
            if quote:
                quotes.append(quote)
    return quotes

if __name__ == "__main__":
    if len(sys.argv) > 1:
        input_text = sys.argv[1]
    else:
        # Read from stdin
        input_text = sys.stdin.read()
    
    quotes = parse_all(input_text)
    print(json.dumps(quotes, indent=2, ensure_ascii=False))