import argparse
import csv
import sys
from collections import defaultdict
from datetime import datetime

def parse_date(date_str):
    return datetime.strptime(date_str, "%m/%d/%Y %H:%M:%S %p")

def find_column(headers, name):
    return headers.index(name)

def main():
    parser = argparse.ArgumentParser(prog="borough_complaints.py", 
                                   description="Count NYC 311 complaints by type and borough for date range")
    parser.add_argument("-i", "--input", required=True, help="Input CSV file")
    parser.add_argument("-s", "--start", required=True, help="Start date MM/DD/YYYY")
    parser.add_argument("-e", "--end", required=True, help="End date MM/DD/YYYY")
    parser.add_argument("-o", "--output", required=False, help="Output CSV file (optional)")
    
    args = parser.parse_args()
    
    start_date = parse_date(args.start)
    end_date = parse_date(args.end)
    if not start_date or not end_date:
        print("Error: Invalid date format. Use MM/DD/YYYY", file=sys.stderr)
        sys.exit(1)
    
    counts = defaultdict(int)
    
    try:
        with open(args.input, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            headers = next(reader)
            
            date_col = find_column(headers, 'Created Date')
            borough_col = find_column(headers, 'Borough')
            type_col = find_column(headers, 'Complaint Type')
            
            if None in [date_col, borough_col, type_col]:
                print("Error: Required columns not found", file=sys.stderr)
                sys.exit(1)
            
            for row in reader:
                if len(row) <= max(date_col, borough_col, type_col):
                    continue
                    
                date_str = row[date_col].strip()
                borough = row[borough_col].strip()
                complaint_type = row[type_col].strip()
                
                if not all([date_str, borough, complaint_type]):
                    continue
                
                creation_date = parse_date(date_str)
                if start_date <= creation_date <= end_date:
                    counts[(complaint_type, borough)] += 1
    
    except FileNotFoundError:
        print(f"Error: File '{args.input}' not found", file=sys.stderr)
        sys.exit(1)
    
    print("complaint type,borough,count")
    for (ctype, borough), count in sorted(counts.items()):
        print(f"{ctype},{borough},{count}")
    
    if args.output:
        with open(args.output, 'w') as f:
            print("complaint type,borough,count", file=f)
            for (ctype, borough), count in sorted(counts.items()):
                print(f"{ctype},{borough},{count}", file=f)

if __name__ == "__main__":
    main()


