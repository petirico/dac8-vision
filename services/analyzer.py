from utils.constants import KNOWN_EXCHANGES, TORNADO_CASH_ADDRESSES, KNOWN_CONTRACTS

class Analyzer:
    def __init__(self):
        pass

    def analyze_transaction(self, tx, wallet_address):
        """
        Analyze single transaction for DAC8 compliance
        """
        result = {
            'dac8_reportable': False,
            'risk_flag': 'none',
            'category': 'unknown',
            'notes': '',
            'recommendation': ''
        }
        
        # Rule 1: ALL transactions are potentially reportable under DAC8
        result['dac8_reportable'] = True
        
        to_address = tx.get('to', '').lower()
        from_address = tx.get('from', '').lower()
        wallet_address = wallet_address.lower()
        
        # Rule 2: Identify transaction category
        if to_address in KNOWN_EXCHANGES:
            if float(tx.get('value', 0)) > 0:
                result['category'] = 'disposal'  # Sending to exchange = sell
            else:
                result['category'] = 'acquisition'  # Receiving from exchange = buy
        
        elif from_address == wallet_address:
            result['category'] = 'transfer_out'
        
        elif to_address == wallet_address:
            result['category'] = 'transfer_in'
            
        # Identify contract interactions
        if to_address in KNOWN_CONTRACTS:
            contract_name = KNOWN_CONTRACTS[to_address]
            if 'Tornado' in contract_name:
                result['category'] = 'mixer_interaction'
            elif 'Staking' in contract_name:
                 result['category'] = 'staking_deposit'
        
        # Rule 3: Check for red flags
        
        # Mixer detection
        if to_address in TORNADO_CASH_ADDRESSES:
            result['risk_flag'] = 'critical'
            result['notes'] = 'CRITICAL: Tornado Cash interaction detected'
            result['recommendation'] = 'This transaction will be heavily scrutinized. Prepare detailed explanation and source of funds documentation.'
        
        # Large transfer (>10K EUR)
        value_eur = float(tx.get('value_eur', 0))
        if value_eur > 10000:
            if result['risk_flag'] == 'none':
                result['risk_flag'] = 'medium'
            result['notes'] += ' Large transaction (>10K EUR) - ensure documentation exists.'
            result['recommendation'] += ' Keep invoice/contract for this transaction.'
            
        return result

    def calculate_compliance_score(self, scan_results):
        """
        Calculate compliance score based on multiple factors
        """
        score = 100
        
        # 1. Red flags penalties
        red_flags = scan_results.get('red_flags', [])
        critical_flags = len([f for f in red_flags if f['severity'] == 'critical'])
        high_flags = len([f for f in red_flags if f['severity'] == 'high'])
        medium_flags = len([f for f in red_flags if f['severity'] == 'medium'])
        
        score -= (critical_flags * 20)
        score -= (high_flags * 10)
        score -= (medium_flags * 5)
        
        # 2. Transaction coverage (Mock logic for now since we don't have full documentation status in raw txs usually)
        reportable = scan_results.get('reportable_transactions', 0)
        total = scan_results.get('total_transactions', 0)
        
        if total > 0:
             coverage = reportable / total
             if coverage < 0.7:
                score -= 20
             elif coverage < 0.9:
                score -= 10

        # Ensure score stays in [0, 100]
        return max(0, min(100, score))

    def detect_red_flags(self, transactions, wallet_address):
        """
        Run all red flag rules on a list of transactions
        """
        detected_flags = []
        
        for tx in transactions:
            analysis = self.analyze_transaction(tx, wallet_address)
            
            if analysis['risk_flag'] != 'none':
                flag = {
                    'type': analysis['category'] if analysis['category'] != 'unknown' else 'suspicious_activity',
                    'severity': analysis['risk_flag'],
                    'transaction': tx,
                    'description': analysis['notes'],
                    'recommendation': analysis['recommendation'],
                    'tx_hash': tx.get('hash', tx.get('tx_hash', 'unknown'))
                }
                detected_flags.append(flag)
                
        return detected_flags

