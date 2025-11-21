import config
from datetime import datetime, timedelta
import random
from models.database import Database
from utils.constants import KNOWN_EXCHANGES, TORNADO_CASH_ADDRESSES

class Scanner:
    def __init__(self):
        self.db = Database()

    def scan_wallet(self, wallet_address, chain, start_date, end_date, depth=1):
        """
        Main method to scan a wallet.
        Returns a dictionary containing all scan results.
        """
        scan_id = f"scn_{int(datetime.now().timestamp())}"
        
        print(f"Starting scan for {wallet_address} on {chain} (Depth: {depth})")
        
        if config.USE_MOCK_DATA:
            mock_data = self._generate_mock_data(scan_id, wallet_address, chain, depth)
            
            # Try to save mock data to DB if DB is connected (for testing connection)
            if not self.db.use_mock:
                 print("Saving Mock Data to Real DB...")
                 self.db.save_scan(mock_data)
                 self.db.save_transactions(mock_data['transactions'])
            
            return mock_data
        
        # Real implementation would go here
        # 1. Fetch transactions
        # 2. Analyze compliance
        # 3. Detect red flags
        # 4. Save to DB
        
        return {}

    def _generate_mock_data(self, scan_id, wallet_address, chain, depth):
        """Generate realistic mock data for demonstration"""
        
        # Mock Transactions
        transactions = [
            {
                'tx_id': 'tx_001',
                'scan_id': scan_id,
                'tx_hash': '0xabc123...',
                'timestamp': '2024-03-15 14:23',
                'from_address': wallet_address,
                'to_address': '0x8c7D...',
                'value': 1.5,
                'token': 'ETH',
                'value_eur': 3450.00,
                'tx_type': 'transfer_out',
                'gas_fee': 0.002,
                'degree': 1,
                'dac8_reportable': True,
                'risk_flag': 'low',
                'documentation_status': 'missing'
            },
            {
                'tx_id': 'tx_002',
                'scan_id': scan_id,
                'tx_hash': '0xdef456...',
                'timestamp': '2024-05-20 09:15',
                'from_address': '0x9f3E...',
                'to_address': wallet_address,
                'value': 0.5,
                'token': 'ETH',
                'value_eur': 1200.00,
                'tx_type': 'transfer_in',
                'gas_fee': 0.001,
                'degree': 1,
                'dac8_reportable': True,
                'risk_flag': 'low',
                'documentation_status': 'complete'
            },
            {
                'tx_id': 'tx_003',
                'scan_id': scan_id,
                'tx_hash': '0xghi789...',
                'timestamp': '2024-06-10 11:30',
                'from_address': wallet_address,
                'to_address': '0x7a250d5630B4cF539739dF2C5dAcb4c659F2488D', # Uniswap
                'value': 10.0,
                'token': 'USDC',
                'value_eur': 9200.00,
                'tx_type': 'disposal', # Stablecoin disposal
                'gas_fee': 0.005,
                'degree': 1,
                'dac8_reportable': True,
                'risk_flag': 'medium',
                'documentation_status': 'missing'
            },
             {
                'tx_id': 'tx_004',
                'scan_id': scan_id,
                'tx_hash': '0xjkl012...',
                'timestamp': '2024-07-01 16:45',
                'from_address': wallet_address,
                'to_address': '0x722122dF12D4e14e13Ac3b6895a86e84145b6967', # Tornado
                'value': 0.1,
                'token': 'ETH',
                'value_eur': 230.00,
                'tx_type': 'mixer_interaction',
                'gas_fee': 0.01,
                'degree': 1,
                'dac8_reportable': True,
                'risk_flag': 'critical',
                'documentation_status': 'missing'
            },
             {
                'tx_id': 'tx_005',
                'scan_id': scan_id,
                'tx_hash': '0xmno345...',
                'timestamp': '2024-08-15 10:00',
                'from_address': '0xStakingContract...',
                'to_address': wallet_address,
                'value': 0.05,
                'token': 'ETH',
                'value_eur': 115.00,
                'tx_type': 'staking_reward',
                'gas_fee': 0.000,
                'degree': 1,
                'dac8_reportable': True,
                'risk_flag': 'medium', # Unreported income risk
                'documentation_status': 'complete'
            }
        ]
        
        # Mock Red Flags
        red_flags = [
            {
                'type': 'mixer_interaction',
                'severity': 'critical',
                'description': 'Transaction to Tornado Cash detected',
                'recommendation': 'Declare this transaction explicitly with explanation',
                'tx_hash': '0xjkl012...'
            },
            {
                'type': 'staking_unreported',
                'severity': 'medium',
                'description': 'Staking rewards detected but potentially undeclared',
                'recommendation': 'Ensure staking income is added to your tax return',
                'tx_hash': '0xmno345...'
            },
            {
                'type': 'large_unreported',
                'severity': 'medium',
                'description': 'Large transfer (>10k) without clear documentation',
                'recommendation': 'Keep invoice/contract for this transaction',
                'tx_hash': '0xghi789...' # Slightly under 10k in mock but good for example
            }
        ]

        # Mock Degree 2 Data (if depth 2)
        degree_2_data = []
        if depth == 2:
            degree_2_data = [
                {
                    'source': wallet_address,
                    'intermediate': '0x8c7D...',
                    'destination': '0x3f8A...',
                    'value': 1.5,
                    'value_eur': 3450.00,
                    'relationship': 'transfer_chain'
                },
                {
                    'source': wallet_address,
                    'intermediate': '0x8c7D...',
                    'destination': wallet_address,
                    'value': 0.5,
                    'value_eur': 1150.00,
                    'relationship': 'circular_flow'
                }
            ]
            
        patterns = []
        if depth == 2:
             patterns = [
                 {
                     'type': 'circular_flow',
                     'severity': 'high',
                     'description': 'Detected circular transactions (funds returned to origin)',
                     'recommendation': 'Circular flows may indicate wash trading. Prepare explanation.'
                 }
             ]

        return {
            'scan_id': scan_id,
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'wallet_address': wallet_address,
            'total_transactions': 234, # Fake total for overview
            'reportable_transactions': 189,
            'compliance_score': 65,
            'risk_level': 'medium',
            'total_acquisitions_eur': 45000.00,
            'total_disposals_eur': 38000.00,
            'total_transfers_out_eur': 15000.00,
            'total_transfers_in_eur': 12000.00,
            'staking_rewards_eur': 1200.00,
            'transactions': transactions,
            'red_flags': red_flags,
            'degree_2_data': degree_2_data,
            'patterns_detected': patterns
        }

