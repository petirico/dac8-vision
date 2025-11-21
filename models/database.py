import gspread
from oauth2client.service_account import ServiceAccountCredentials
import pandas as pd
import config
import os
import json
import traceback

class Database:
    def __init__(self):
        self.client = None
        self.sheet = None
        # Use USE_MOCK_DB to determine if we should connect
        self.use_mock = config.USE_MOCK_DB
        
        if not self.use_mock:
            self.connect()

    def connect(self):
        """Connect to Google Sheets using credentials"""
        try:
            if not os.path.exists(config.GOOGLE_KEY_PATH):
                print(f"Warning: {config.GOOGLE_KEY_PATH} not found. Switching to Mock DB Mode.")
                self.use_mock = True
                return

            scope = [
                "https://spreadsheets.google.com/feeds",
                "https://www.googleapis.com/auth/drive"
            ]
            creds = ServiceAccountCredentials.from_json_keyfile_name(config.GOOGLE_KEY_PATH, scope)
            self.client = gspread.authorize(creds)
            
            # Print service account email for debugging
            try:
                with open(config.GOOGLE_KEY_PATH) as f:
                    key_data = json.load(f)
                    print(f"Using Service Account: {key_data.get('client_email')}")
            except:
                pass
            
            try:
                if config.GOOGLE_SHEET_ID:
                    print(f"Connecting to Google Sheet by ID: {config.GOOGLE_SHEET_ID}")
                    self.sheet = self.client.open_by_key(config.GOOGLE_SHEET_ID)
                else:
                    print(f"Connecting to Google Sheet by Name: {config.GOOGLE_SHEET_NAME}")
                    self.sheet = self.client.open(config.GOOGLE_SHEET_NAME)
                
                self.initialize_sheets()
                print("✅ Connected to Google Sheets successfully")
                
            except gspread.exceptions.SpreadsheetNotFound:
                if config.GOOGLE_SHEET_ID:
                    print(f"❌ Spreadsheet with ID '{config.GOOGLE_SHEET_ID}' not found. Please ensure you have shared the sheet with the service account.")
                else:
                    print(f"Spreadsheet '{config.GOOGLE_SHEET_NAME}' not found. Creating it...")
                    try:
                        self.sheet = self.client.create(config.GOOGLE_SHEET_NAME)
                        self.initialize_sheets()
                        print("✅ Created new spreadsheet")
                    except Exception as create_error:
                        print(f"Error creating spreadsheet: {create_error}")
                        raise
                
        except Exception as e:
            print(f"Error connecting to Google Sheets: {e}")
            traceback.print_exc()
            print("Switching to Mock DB Mode.")
            self.use_mock = True

    def initialize_sheets(self):
        """Create required worksheets if they don't exist"""
        required_sheets = [
            'scans', 'transactions', 'compliance_summary', 
            'red_flags', 'degree_2_graph', 'price_cache'
        ]
        
        existing_sheets = [ws.title for ws in self.sheet.worksheets()]
        
        for sheet_name in required_sheets:
            if sheet_name not in existing_sheets:
                self.sheet.add_worksheet(title=sheet_name, rows=100, cols=20)
                # Add headers
                ws = self.sheet.worksheet(sheet_name)
                if sheet_name == 'scans':
                    ws.append_row(['scan_id', 'wallet_address', 'chain', 'start_date', 'end_date', 'scan_depth', 'status', 'created_at', 'completed_at'])
                elif sheet_name == 'transactions':
                    ws.append_row(['tx_id', 'scan_id', 'tx_hash', 'timestamp', 'from_address', 'to_address', 'value', 'token', 'value_eur', 'tx_type', 'gas_fee', 'degree', 'dac8_reportable', 'risk_flag'])
                # Add other headers as needed
                
        # Remove default 'Sheet1' if it exists and we have other sheets
        if 'Sheet1' in existing_sheets and len(self.sheet.worksheets()) > 1:
             try:
                 sheet1 = self.sheet.worksheet('Sheet1')
                 self.sheet.del_worksheet(sheet1)
             except:
                 pass

    def save_scan(self, scan_data):
        """Save scan metadata"""
        if self.use_mock:
            print("[MOCK DB] Saving scan data to database")
            return
            
        try:
            ws = self.sheet.worksheet('scans')
            # Ensure data order matches headers
            row = [
                scan_data.get('scan_id'),
                scan_data.get('wallet_address'),
                scan_data.get('chain', 'ethereum'),
                str(scan_data.get('start_date', '')),
                str(scan_data.get('end_date', '')),
                scan_data.get('scan_depth', 1),
                'completed',
                scan_data.get('timestamp'),
                scan_data.get('timestamp')
            ]
            ws.append_row(row)
            print(f"Saved scan {scan_data.get('scan_id')} to Sheets")
        except Exception as e:
            print(f"Error saving scan: {e}")

    def save_transactions(self, transactions):
        """Save transactions list"""
        if self.use_mock:
            print(f"[MOCK DB] Saving {len(transactions)} transactions to database")
            return

        if not transactions:
            return

        try:
            ws = self.sheet.worksheet('transactions')
            rows = []
            for tx in transactions:
                rows.append([
                    tx.get('tx_id'),
                    tx.get('scan_id'),
                    tx.get('tx_hash'),
                    str(tx.get('timestamp')),
                    tx.get('from_address'),
                    tx.get('to_address'),
                    tx.get('value'),
                    tx.get('token'),
                    tx.get('value_eur'),
                    tx.get('tx_type'),
                    tx.get('gas_fee'),
                    tx.get('degree', 1),
                    'yes' if tx.get('dac8_reportable') else 'no',
                    tx.get('risk_flag')
                ])
            
            ws.append_rows(rows)
            print(f"Saved {len(rows)} transactions to Sheets")
        except Exception as e:
            print(f"Error saving transactions: {e}")
            
    def get_transactions(self, scan_id):
        """Retrieve transactions for a scan"""
        if self.use_mock:
            return []
            
        try:
            ws = self.sheet.worksheet('transactions')
            records = ws.get_all_records()
            return [r for r in records if r['scan_id'] == scan_id]
        except Exception as e:
            print(f"Error fetching transactions: {e}")
            return []
