import pandas as pd
from typing import List, Dict, Any
from datetime import datetime
import os

class StatementParser:
    def __init__(self):
        # Basic category mapping (this could be shifted to config later)
        self.category_patterns = {
            "Dining": ["Zomato", "Swiggy", "Restaurant", "Starbucks", "Cafe"],
            "Groceries": ["BigBasket", "Supermarket", "Grofers", "Zepto"],
            "Travel": ["Uber", "Ola", "MakeMyTrip", "Indigo", "AirIndia", "Hotel"],
            "Shopping": ["Amazon", "Flipkart", "Myntra"],
            "Utilities": ["Airtel", "Jio", "Electricity", "Water"]
        }

    def parse_csv(self, file_path: str, card_id: int, col_map: Dict[str, str]) -> List[Dict[str, Any]]:
        """
        col_map should contain mapping for: date, merchant, amount
        Example: {"date": "Transaction Date", "merchant": "Description", "amount": "Amount"}
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")

        df = pd.read_csv(file_path)
        
        # Simple cleanup
        df = df.dropna(subset=[col_map["date"], col_map["amount"]])
        
        transactions = []
        for _, row in df.iterrows():
            merchant = str(row[col_map["merchant"]])
            category = self.auto_categorize(merchant)
            
            # Try to parse date
            try:
                raw_date = row[col_map["date"]]
                if isinstance(raw_date, datetime):
                    dt = raw_date
                else:
                    dt = pd.to_datetime(raw_date).to_pydatetime()
            except:
                dt = datetime.now() # Fallback

            transactions.append({
                "card_id": card_id,
                "date": dt,
                "merchant": merchant,
                "amount": float(row[col_map["amount"]]),
                "category": category
            })
            
        return transactions

    def parse_pdf(self, file_path: str, card_id: int) -> List[Dict[str, Any]]:
        import pdfplumber
        import re

        transactions = []
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                # Basic line-by-line parsing as a fallback, but let's try table extraction first
                tables = page.extract_tables()
                for table in tables:
                    for row in table:
                        # Heuristic: Find rows that look like transactions
                        # (Date, Description, Amount)
                        if not row or len(row) < 2:
                            continue
                        
                        row_str = " ".join([str(cell) for cell in row if cell])
                        
                        # Try to find a date and an amount in the row
                        date_match = re.search(r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})', row_str)
                        # Amount match (digits with decimal, often at the end or in a specific col)
                        # We'll look for currency-like strings
                        amount_match = re.search(r'(\d+[\.,]\d{2})', row_str.replace(",", ""))
                        
                        if date_match and amount_match:
                            try:
                                dt = pd.to_datetime(date_match.group(1)).to_pydatetime()
                                amount = float(amount_match.group(1))
                                merchant = row_str.replace(date_match.group(1), "").replace(amount_match.group(1), "").strip()
                                # Clean up merchant name
                                merchant = re.sub(r'\s+', ' ', merchant).strip()
                                
                                transactions.append({
                                    "card_id": card_id,
                                    "date": dt,
                                    "merchant": merchant,
                                    "amount": amount,
                                    "category": self.auto_categorize(merchant)
                                })
                            except:
                                continue
        
        return transactions

    def auto_categorize(self, merchant: str) -> str:
        merchant_lower = merchant.lower()
        for category, patterns in self.category_patterns.items():
            if any(p.lower() in merchant_lower for p in patterns):
                return category
        return "Uncategorized"
