# 🔍 DAC8 VISION - SPECIFICATION COMPLÈTE
## Outil de Conformité Fiscale Crypto | Pour Gemini AI - Build Instructions

---

## 📋 TABLE DES MATIÈRES

1. [Vue d'ensemble](#vue-densemble)
2. [Context DAC8](#context-dac8)
3. [Architecture technique](#architecture-technique)
4. [Base de données (Google Sheets)](#base-de-données-google-sheets)
5. [APIs et intégrations](#apis-et-intégrations)
6. [Analyse de conformité](#analyse-de-conformité)
7. [Scanning multi-degrés](#scanning-multi-degrés)
8. [Structure du code](#structure-du-code)
9. [Interface utilisateur](#interface-utilisateur)
10. [Déploiement](#déploiement)

---

## 🎯 VUE D'ENSEMBLE

### Objectif
Outil d'analyse de conformité fiscale DAC8 pour wallets crypto. Permet aux utilisateurs de :
- Scanner un wallet address
- Voir TOUTES les transactions (avec analyse fiscale)
- Identifier ce qui doit être déclaré selon DAC8
- Indicateurs de risque par transaction
- Scan jusqu'à 2 degrés de profondeur (wallet → destinations → leurs destinations)
- Export rapport compliance format autorités fiscales

### Use Cases Principaux

**Use Case 1 : Self-Assessment**
- Utilisateur EU paste son wallet
- Outil analyse toutes transactions 2024-2025
- Montre ce qu'il doit déclarer
- Export PDF pour comptable

**Use Case 2 : Pre-Declaration Check**
- Avant de soumettre déclaration fiscale
- Vérifier qu'on n'a rien manqué
- Voir red flags potentiels
- Simulation "ce que le fisc verra"

**Use Case 3 : Audit Preparation**
- En cas de contrôle fiscal
- Avoir documentation claire
- Prouver transparence
- Anticiper questions administration

### DAC8 Compliance Focus
- Application à partir 1er janvier 2026
- Premiers rapports dus 31 janvier 2027
- Couvre TOUTES transactions crypto (même wallet-to-wallet)
- Échanges automatiques info entre pays EU

---

## 📖 CONTEXT DAC8

### Qu'est-ce que DAC8 ?

**DAC8 (Directive on Administrative Cooperation 8)** est la 8ème révision de la directive EU sur la coopération administrative fiscale. Elle étend l'échange automatique d'informations fiscales aux crypto-actifs.

### Timeline Importante

```
17 Oct 2023  → DAC8 adoptée par EU
31 Dec 2025  → Deadline transposition nationale
1 Jan 2026   → Application des règles
31 Jan 2027  → Premiers rapports échangés (année 2026)
30 Sep 2027  → Premiers échanges info entre pays
```

### Qui est Concerné ?

**Reporting Crypto-Asset Service Providers (RCASPs)** :
- Exchanges centralisés (Binance, Coinbase, Kraken)
- Exchanges décentralisés (Uniswap, PancakeSwap)
- Wallet providers
- Crypto brokers
- Payment processors crypto
- **TOUT acteur facilitant transactions crypto**

**Note critique** : DAC8 s'applique même aux providers NON-EU qui ont clients EU.

### Types de Transactions Reportables

#### 1. **Exchanges (Échanges)**
```
Crypto A → Crypto B
Example: 1 ETH → 2000 USDC
```
**Reportable info** :
- Date/heure transaction
- Type crypto-asset (ETH, USDC)
- Montant en crypto
- Fair market value en EUR au moment
- Fees payés

#### 2. **Acquisitions (Achats)**
```
Fiat → Crypto
Example: 1000 EUR → 0.5 ETH
```
**Reportable info** :
- Montant fiat dépensé
- Crypto reçu
- Exchange utilisé
- Fair market value

#### 3. **Disposals (Ventes)**
```
Crypto → Fiat
Example: 0.5 ETH → 1200 EUR
```
**Reportable info** :
- Crypto vendu
- Fiat reçu
- Capital gain/loss
- Exchange utilisé

#### 4. **Transfers (Transferts)**
```
Wallet A → Wallet B (même personne ou pas)
Example: 0.1 BTC de Coinbase vers hardware wallet
```
**Reportable info** :
- Type transfer (internal, external, cross-border)
- Fair market value au moment
- Addresses source et destination
- **⚠️ CRITIQUE : Même transfers wallet-to-wallet sont reportables !**

#### 5. **Staking Rewards**
```
Staking ETH → Rewards reçus
Example: 10 ETH staked → 0.3 ETH rewards/an
```
**Reportable info** :
- Montant rewards
- Fair market value
- Fréquence (daily, monthly)

#### 6. **Airdrops / Forks**
```
Nouvelle crypto reçue gratuitement
Example: 100 UNI tokens airdrop
```
**Reportable info** :
- Type event (airdrop, fork, etc)
- Montant reçu
- Fair market value acquisition

#### 7. **DeFi Operations**
```
Liquidity provision, yield farming, lending, borrowing
Example: Deposit 1000 USDC in Aave
```
**Reportable info** :
- Protocol utilisé
- Amounts in/out
- Fees paid
- Rewards earned

### Information Requise par DAC8

**User Identification** :
- Nom complet
- Adresse résidence
- Date naissance
- Pays résidence fiscale
- Tax Identification Number (TIN)

**Transaction Details** :
- Date/timestamp
- Type transaction
- Crypto-asset identifier
- Amount in crypto
- Fair market value EUR
- Fees
- Counterparty (if applicable)

**Aggregate Reporting (Annual)** :
- Total acquisitions
- Total disposals
- Total transfers out
- Total transfers in
- Fair market value holdings (31 Dec)

### Penalties Non-Compliance

**Pour RCASPs** :
- Amendes jusqu'à 10% turnover
- Révocation licence
- Prison (cas graves)

**Pour Taxpayers** :
- Amendes 20-50% montant non-déclaré
- Intérêts retard
- Poursuites pénales (fraude)

### Red Flags Fiscaux

Ces patterns déclenchent automatiquement alerts administration :

1. **High-Volume Trading Sans Déclaration**
   - >100 transactions/an non-rapportées
   
2. **Mixer/Tumbler Usage**
   - Tornado Cash interactions
   - Privacy coins (Monero)
   
3. **Cross-Border Transfers Non-Expliqués**
   - Gros montants vers juridictions fiscales douteuses
   
4. **Staking Rewards Non-Déclarés**
   - Revenus passifs non-rapportés
   
5. **NFT Sales Omissions**
   - Ventes NFT >10K EUR non-déclarées
   
6. **Wash Trading Patterns**
   - Buy/sell même asset rapidement (manipulation)
   
7. **Inconsistent Reporting**
   - Exchange reports ≠ user declaration

---

## 🏗️ ARCHITECTURE TECHNIQUE

### Stack Technologique

```
Backend: Python 3.11+
Database: Google Sheets (via key.json)
Blockchain APIs:
  - Etherscan API (Ethereum)
  - Polygonscan API (Polygon)
  - BscScan API (BSC)
  - Arbiscan API (Arbitrum)
  - Moralis API (multi-chain aggregated)
Price Data:
  - CoinGecko API (historical prices)
  - CryptoCompare API (backup)
PDF Generation:
  - ReportLab (reports)
Frontend:
  - Streamlit (web interface)
  - Alternative: Flask + Vue.js
Deploy:
  - Streamlit Cloud (easiest)
  - Railway.app
  - Render.com
```

### Architecture Diagram

```
┌─────────────────────────────────────────────┐
│         STREAMLIT WEB INTERFACE             │
│  ┌──────────────┐  ┌──────────────────┐   │
│  │ Wallet Input │  │  Scan Settings   │   │
│  │  0x123...    │  │  • Degrees: 2    │   │
│  │  Chain: ETH  │  │  • Date: 2024    │   │
│  └──────────────┘  └──────────────────┘   │
└─────────────┬───────────────────────────────┘
              │
              │ Submit scan
              │
┌─────────────▼───────────────────────────────┐
│       PYTHON BACKEND (SCANNER)              │
│  ┌───────────────────────────────────┐     │
│  │  Transaction Fetcher              │     │
│  │  • Etherscan API                  │     │
│  │  • Moralis API                    │     │
│  │  • Parse all transactions         │     │
│  └──────────┬────────────────────────┘     │
│             │                                │
│  ┌──────────▼────────────────────────┐     │
│  │  Price Resolver                    │     │
│  │  • Fetch historical prices         │     │
│  │  • EUR conversion                  │     │
│  └──────────┬────────────────────────┘     │
│             │                                │
│  ┌──────────▼────────────────────────┐     │
│  │  DAC8 Analyzer                     │     │
│  │  • Categorize transactions         │     │
│  │  • Calculate reportable amounts    │     │
│  │  • Flag red flags                  │     │
│  │  • Generate compliance score       │     │
│  └──────────┬────────────────────────┘     │
│             │                                │
│  ┌──────────▼────────────────────────┐     │
│  │  Multi-Degree Scanner              │     │
│  │  • Scan degree 1 (direct)          │     │
│  │  • Scan degree 2 (indirect)        │     │
│  │  • Build transaction graph         │     │
│  └──────────┬────────────────────────┘     │
└─────────────┼────────────────────────────────┘
              │
              │ Store results
              │
┌─────────────▼───────────────────────────────┐
│      GOOGLE SHEETS (DATABASE)               │
│  ┌─────────────────────────────────┐       │
│  │  scan_results                   │       │
│  │  transactions                   │       │
│  │  compliance_scores              │       │
│  │  red_flags                      │       │
│  └─────────────────────────────────┘       │
└─────────────┬───────────────────────────────┘
              │
              │ Generate report
              │
┌─────────────▼───────────────────────────────┐
│      REPORT GENERATOR                       │
│  • PDF Export                               │
│  • CSV Export                               │
│  • Dashboard View                           │
└─────────────────────────────────────────────┘
```

---

## 📊 BASE DE DONNÉES (GOOGLE SHEETS)

### Setup Google Sheets API

Même setup que Balance Alerts (voir spec précédente pour détails key.json).

### Structure Google Sheets

**Créer 6 feuilles dans le même fichier :**

---

#### Sheet 1 : `scans` (Scans effectués)

| scan_id | wallet_address | chain | start_date | end_date | scan_depth | status | created_at | completed_at |
|---------|----------------|-------|------------|----------|------------|--------|------------|--------------|
| scn_001 | 0x742d35... | ethereum | 2024-01-01 | 2025-11-22 | 2 | completed | 2025-11-22T10:00:00Z | 2025-11-22T10:05:23Z |
| scn_002 | 0x8c7D... | polygon | 2024-01-01 | 2025-11-22 | 1 | completed | 2025-11-22T11:00:00Z | 2025-11-22T11:02:15Z |

**Colonnes :**
- `scan_id` : Unique identifier
- `wallet_address` : Adresse scannée
- `chain` : ethereum | polygon | bsc | arbitrum | all
- `start_date` : Date début période analyse
- `end_date` : Date fin période analyse
- `scan_depth` : 1 ou 2 (degrés)
- `status` : pending | processing | completed | error
- `created_at` : Timestamp début scan
- `completed_at` : Timestamp fin scan

---

#### Sheet 2 : `transactions` (Toutes transactions détectées)

| tx_id | scan_id | tx_hash | timestamp | from_address | to_address | value | token | value_eur | tx_type | gas_fee | degree | dac8_reportable | risk_flag |
|-------|---------|---------|-----------|--------------|------------|-------|-------|-----------|---------|---------|--------|----------------|-----------|
| tx_001 | scn_001 | 0xabc... | 2024-03-15T14:23:00Z | 0x742d... | 0x8c7D... | 1.5 | ETH | 3450.00 | transfer_out | 0.002 | 1 | yes | low |
| tx_002 | scn_001 | 0xdef... | 2024-05-20T09:15:00Z | 0x9f3E... | 0x742d... | 0.5 | ETH | 1200.00 | transfer_in | 0.001 | 1 | yes | low |

**Colonnes :**
- `tx_id` : Unique identifier
- `scan_id` : Foreign key vers scans
- `tx_hash` : Hash transaction blockchain
- `timestamp` : Date/heure transaction
- `from_address` : Émetteur
- `to_address` : Destinataire
- `value` : Montant en crypto
- `token` : ETH, USDC, DAI, etc
- `value_eur` : Fair market value EUR au moment
- `tx_type` : Voir types ci-dessous
- `gas_fee` : Frais transaction
- `degree` : 1 (direct) ou 2 (indirect)
- `dac8_reportable` : yes | no | uncertain
- `risk_flag` : none | low | medium | high | critical

**Types de transactions (tx_type)** :
- `transfer_out` : Transfert sortant
- `transfer_in` : Transfert entrant
- `exchange` : Swap crypto-to-crypto
- `acquisition` : Achat fiat-to-crypto
- `disposal` : Vente crypto-to-fiat
- `staking_deposit` : Dépôt staking
- `staking_reward` : Récompense staking
- `airdrop` : Airdrop reçu
- `defi_deposit` : Dépôt DeFi protocol
- `defi_withdrawal` : Retrait DeFi protocol
- `nft_purchase` : Achat NFT
- `nft_sale` : Vente NFT
- `contract_interaction` : Autre interaction smart contract

---

#### Sheet 3 : `compliance_summary` (Résumé conformité par scan)

| scan_id | total_transactions | reportable_transactions | total_acquisitions_eur | total_disposals_eur | total_transfers_out_eur | total_transfers_in_eur | staking_rewards_eur | compliance_score | risk_level |
|---------|-------------------|------------------------|----------------------|--------------------|-----------------------|----------------------|-------------------|----------------|-----------|
| scn_001 | 234 | 189 | 45000.00 | 38000.00 | 15000.00 | 12000.00 | 1200.00 | 65 | medium |
| scn_002 | 89 | 67 | 12000.00 | 8000.00 | 3000.00 | 2500.00 | 0 | 85 | low |

**Colonnes :**
- `scan_id` : Foreign key
- `total_transactions` : Nombre total transactions
- `reportable_transactions` : Combien doivent être reportées DAC8
- `total_acquisitions_eur` : Achats crypto totaux (EUR)
- `total_disposals_eur` : Ventes crypto totales (EUR)
- `total_transfers_out_eur` : Transfers sortants (EUR)
- `total_transfers_in_eur` : Transfers entrants (EUR)
- `staking_rewards_eur` : Rewards staking (EUR)
- `compliance_score` : Score 0-100 (voir calcul ci-dessous)
- `risk_level` : low | medium | high | critical

---

#### Sheet 4 : `red_flags` (Drapeaux rouges détectés)

| flag_id | scan_id | tx_id | flag_type | severity | description | recommendation |
|---------|---------|-------|-----------|----------|-------------|----------------|
| flg_001 | scn_001 | tx_045 | mixer_interaction | high | Transaction to Tornado Cash detected | Declare this transaction explicitly with explanation |
| flg_002 | scn_001 | tx_089 | large_unreported | medium | Transfer >10K EUR not on exchange | Ensure proper documentation exists |

**Colonnes :**
- `flag_id` : Unique identifier
- `scan_id` : Foreign key
- `tx_id` : Foreign key (quelle transaction)
- `flag_type` : Type de red flag (voir liste ci-dessous)
- `severity` : low | medium | high | critical
- `description` : Explication flag
- `recommendation` : Action recommandée

**Types de Red Flags** :
- `mixer_interaction` : Usage Tornado Cash ou similaire
- `privacy_coin` : Transaction Monero, Zcash
- `large_unreported` : Gros montant sans documentation
- `high_frequency_trading` : Pattern day trading
- `cross_border_transfer` : Vers juridiction douteuse
- `inconsistent_reporting` : Incohérence déclaration
- `wash_trading` : Pattern manipulation
- `missing_cost_basis` : Pas de preuve achat initial
- `staking_unreported` : Rewards pas déclarés
- `nft_undeclared` : Vente NFT non-rapportée
- `defi_income_unreported` : Yields DeFi non-déclarés

---

#### Sheet 5 : `degree_2_graph` (Graph des relations degré 2)

| graph_id | scan_id | source_wallet | intermediate_wallet | destination_wallet | total_flow_eur | transaction_count | relationship_type |
|----------|---------|---------------|--------------------|--------------------|----------------|------------------|-------------------|
| grp_001 | scn_001 | 0x742d... | 0x8c7D... | 0x3f8A... | 5000.00 | 12 | transfer_chain |
| grp_002 | scn_001 | 0x742d... | 0x9f3E... | 0x742d... | 2000.00 | 5 | circular_flow |

**Colonnes :**
- `graph_id` : Unique identifier
- `scan_id` : Foreign key
- `source_wallet` : Wallet origine (celui scanné)
- `intermediate_wallet` : Wallet intermédiaire (degré 1)
- `destination_wallet` : Wallet final (degré 2)
- `total_flow_eur` : Montant total flux EUR
- `transaction_count` : Nombre transactions dans chain
- `relationship_type` : Type de relation détectée

**Types de relations** :
- `transfer_chain` : A → B → C (linear)
- `circular_flow` : A → B → A (retour)
- `split_flow` : A → B → {C, D, E} (distribution)
- `aggregation` : {B, C, D} → A (collection)

---

#### Sheet 6 : `price_cache` (Cache prix historiques)

| cache_id | token | date | price_eur | source |
|----------|-------|------|-----------|--------|
| prc_001 | ETH | 2024-03-15 | 2300.00 | coingecko |
| prc_002 | USDC | 2024-03-15 | 0.92 | coingecko |

**Colonnes :**
- `cache_id` : Unique identifier
- `token` : Symbole token (ETH, BTC, USDC)
- `date` : Date (YYYY-MM-DD)
- `price_eur` : Prix en EUR
- `source` : API source (coingecko, cryptocompare)

**Note** : Cache pour éviter appels API répétés

---

## 🔌 APIS ET INTÉGRATIONS

### 1. Blockchain Transaction APIs

#### Etherscan API (Comprehensive)

**Get all transactions for address :**
```python
url = f"https://api.etherscan.io/api"
params = {
    'module': 'account',
    'action': 'txlist',
    'address': wallet_address,
    'startblock': 0,
    'endblock': 99999999,
    'page': 1,
    'offset': 10000,  # Max per page
    'sort': 'asc',
    'apikey': ETHERSCAN_API_KEY
}
```

**Get internal transactions :**
```python
params = {
    'module': 'account',
    'action': 'txlistinternal',
    'address': wallet_address,
    ...
}
```

**Get ERC-20 token transfers :**
```python
params = {
    'module': 'account',
    'action': 'tokentx',
    'address': wallet_address,
    'contractaddress': '',  # Empty = all tokens
    ...
}
```

**Get ERC-721 (NFT) transfers :**
```python
params = {
    'module': 'account',
    'action': 'tokennfttx',
    'address': wallet_address,
    ...
}
```

---

#### Moralis API (Multi-chain Aggregated)

**Advantage** : Single API pour multiple chains

```python
import requests

MORALIS_API_KEY = "your_key"

url = f"https://deep-index.moralis.io/api/v2/{wallet_address}"

headers = {
    "Accept": "application/json",
    "X-API-Key": MORALIS_API_KEY
}

# Get all transactions
response = requests.get(url, headers=headers, params={
    'chain': 'eth',  # or 'polygon', 'bsc', 'arbitrum'
    'from_date': '2024-01-01',
    'to_date': '2025-11-22'
})
```

---

### 2. Price Data APIs

#### CoinGecko API (Historical Prices)

```python
def get_historical_price(token, date):
    """
    Get historical price for token at specific date
    
    Args:
        token: Token symbol (eth, bitcoin, usd-coin)
        date: Date in format DD-MM-YYYY
    
    Returns:
        float: Price in EUR
    """
    
    # CoinGecko free tier
    url = f"https://api.coingecko.com/api/v3/coins/{token}/history"
    params = {
        'date': date,
        'localization': 'false'
    }
    
    response = requests.get(url, params=params)
    data = response.json()
    
    # Get EUR price
    price_eur = data['market_data']['current_price']['eur']
    
    return price_eur
```

**Note** : CoinGecko free tier = 10-50 calls/min selon endpoint

**Token ID mapping** :
```python
TOKEN_IDS = {
    'ETH': 'ethereum',
    'BTC': 'bitcoin',
    'USDC': 'usd-coin',
    'USDT': 'tether',
    'DAI': 'dai',
    'MATIC': 'matic-network',
    'BNB': 'binancecoin',
    # ... add more
}
```

---

### 3. Smart Contract Interaction Detection

**Identify transaction type from contract interaction :**

```python
# Common contract addresses (mainnet)
KNOWN_CONTRACTS = {
    # DEXs
    '0x7a250d5630B4cF539739dF2C5dAcb4c659F2488D': 'Uniswap V2 Router',
    '0xE592427A0AEce92De3Edee1F18E0157C05861564': 'Uniswap V3 Router',
    '0x1111111254EEB25477B68fb85Ed929f73A960582': '1inch Router',
    
    # Staking
    '0x00000000219ab540356cBB839Cbe05303d7705Fa': 'ETH 2.0 Deposit',
    
    # Lending
    '0x7d2768dE32b0b80b7a3454c06BdAc94A69DDc7A9': 'Aave Lending Pool',
    '0x3d9819210A31b4961b30EF54bE2aeD79B9c9Cd3B': 'Compound Comptroller',
    
    # Mixers (RED FLAG!)
    '0x722122dF12D4e14e13Ac3b6895a86e84145b6967': 'Tornado Cash 0.1 ETH',
    '0xD4B88Df4D29F5CedD6857912842cff3b20C8Cfa3': 'Tornado Cash 1 ETH',
    '0x910Cbd523D972eb0a6f4cAe4618aD62622b39DbF': 'Tornado Cash 10 ETH',
}

def identify_transaction_type(tx):
    """
    Identify transaction type from contract address
    """
    to_address = tx['to'].lower()
    
    if to_address in KNOWN_CONTRACTS:
        contract_name = KNOWN_CONTRACTS[to_address]
        
        if 'Uniswap' in contract_name or '1inch' in contract_name:
            return 'exchange', 'low'
        elif 'Staking' in contract_name or 'Deposit' in contract_name:
            return 'staking_deposit', 'low'
        elif 'Aave' in contract_name or 'Compound' in contract_name:
            return 'defi_deposit', 'low'
        elif 'Tornado Cash' in contract_name:
            return 'mixer_interaction', 'critical'  # RED FLAG!
    
    # Default
    if tx['value'] == '0' and tx['input'] != '0x':
        return 'contract_interaction', 'low'
    else:
        return 'transfer_out', 'low'
```

---

## 🔍 ANALYSE DE CONFORMITÉ

### Compliance Score Calculation

**Score Formula (0-100)** :

```python
def calculate_compliance_score(scan_results):
    """
    Calculate compliance score based on multiple factors
    
    Score breakdown:
    - Transaction documentation: 30 points
    - Red flags: -40 points (deducted)
    - Complete reporting: 25 points
    - Historical consistency: 15 points
    - Documentation quality: 15 points
    - Timeliness: 15 points
    """
    
    score = 100  # Start at perfect score
    
    # 1. Red flags penalties
    critical_flags = scan_results['red_flags'].count(severity='critical')
    high_flags = scan_results['red_flags'].count(severity='high')
    medium_flags = scan_results['red_flags'].count(severity='medium')
    
    score -= (critical_flags * 20)  # -20 per critical
    score -= (high_flags * 10)      # -10 per high
    score -= (medium_flags * 5)     # -5 per medium
    
    # 2. Transaction coverage
    reportable = scan_results['reportable_transactions']
    total = scan_results['total_transactions']
    coverage = reportable / total if total > 0 else 0
    
    if coverage < 0.7:
        score -= 20  # Missing >30% transactions
    elif coverage < 0.9:
        score -= 10  # Missing >10% transactions
    
    # 3. Documentation completeness
    transactions_with_notes = scan_results['documented_transactions']
    if (transactions_with_notes / reportable) < 0.5:
        score -= 15  # Less than 50% documented
    
    # 4. Large transaction handling
    large_txs = [tx for tx in scan_results['transactions'] if tx['value_eur'] > 10000]
    undocumented_large = [tx for tx in large_txs if not tx['has_documentation']]
    
    if len(undocumented_large) > 0:
        score -= (len(undocumented_large) * 5)  # -5 per large undocumented
    
    # Ensure score stays in [0, 100]
    score = max(0, min(100, score))
    
    return score
```

**Score Interpretation** :
- 90-100 : Excellent (low risk)
- 75-89 : Good (low-medium risk)
- 60-74 : Fair (medium risk)
- 40-59 : Poor (high risk)
- 0-39 : Critical (very high risk)

---

### Transaction Analysis Rules

**Rule Engine pour chaque transaction :**

```python
def analyze_transaction(tx, wallet_address):
    """
    Analyze single transaction for DAC8 compliance
    
    Returns:
        dict: {
            'dac8_reportable': bool,
            'risk_flag': str,
            'category': str,
            'notes': str,
            'recommendation': str
        }
    """
    
    result = {
        'dac8_reportable': False,
        'risk_flag': 'none',
        'category': 'unknown',
        'notes': '',
        'recommendation': ''
    }
    
    # Rule 1: ALL transactions are potentially reportable
    result['dac8_reportable'] = True
    
    # Rule 2: Identify transaction category
    if tx['to'].lower() in KNOWN_EXCHANGES:
        if tx['value'] > 0:
            result['category'] = 'disposal'  # Sending to exchange = sell
        else:
            result['category'] = 'acquisition'  # Receiving from exchange = buy
    
    elif tx['from'].lower() == wallet_address.lower():
        result['category'] = 'transfer_out'
    
    elif tx['to'].lower() == wallet_address.lower():
        result['category'] = 'transfer_in'
    
    # Rule 3: Check for red flags
    
    # Mixer detection
    if tx['to'].lower() in TORNADO_CASH_ADDRESSES:
        result['risk_flag'] = 'critical'
        result['notes'] = 'CRITICAL: Tornado Cash interaction detected'
        result['recommendation'] = 'This transaction will be heavily scrutinized. Prepare detailed explanation and source of funds documentation.'
    
    # Large transfer (>10K EUR)
    if tx['value_eur'] > 10000:
        if result['risk_flag'] == 'none':
            result['risk_flag'] = 'medium'
        result['notes'] += ' Large transaction (>10K EUR) - ensure documentation exists.'
        result['recommendation'] += ' Keep invoice/contract for this transaction.'
    
    # High frequency (>50 txs/day from this wallet)
    daily_tx_count = count_daily_transactions(wallet_address, tx['timestamp'])
    if daily_tx_count > 50:
        if result['risk_flag'] == 'none':
            result['risk_flag'] = 'low'
        result['notes'] += ' High-frequency trading detected.'
        result['recommendation'] += ' Consider professional tax advisor for trading activity.'
    
    # Cross-border transfer
    if is_cross_border(tx['to']):
        if result['risk_flag'] == 'none':
            result['risk_flag'] = 'low'
        result['notes'] += ' Cross-border transfer detected.'
        result['recommendation'] += ' Document reason for international transfer.'
    
    # Rule 4: Missing cost basis
    if result['category'] == 'disposal' and not has_acquisition_record(tx['token']):
        result['risk_flag'] = 'medium'
        result['notes'] += ' No acquisition record found for this token.'
        result['recommendation'] += ' Find original purchase receipt or use FIFO method.'
    
    return result
```

---

### Red Flag Detection Logic

```python
RED_FLAG_RULES = [
    {
        'name': 'mixer_interaction',
        'check': lambda tx: tx['to'] in TORNADO_CASH_ADDRESSES,
        'severity': 'critical',
        'description': 'Transaction to privacy mixer detected',
        'recommendation': 'Prepare detailed explanation. This will trigger automatic review.'
    },
    {
        'name': 'privacy_coin',
        'check': lambda tx: tx['token'] in ['XMR', 'ZEC', 'DASH'],
        'severity': 'high',
        'description': 'Privacy coin transaction',
        'recommendation': 'Privacy coins subject to extra scrutiny. Document legitimacy.'
    },
    {
        'name': 'large_unreported',
        'check': lambda tx: tx['value_eur'] > 10000 and not tx['on_exchange'],
        'severity': 'medium',
        'description': 'Large peer-to-peer transfer',
        'recommendation': 'Keep contract/invoice for this transaction.'
    },
    {
        'name': 'high_frequency',
        'check': lambda wallet: count_daily_avg_transactions(wallet) > 30,
        'severity': 'low',
        'description': 'High-frequency trading pattern',
        'recommendation': 'Consider declaring as professional trading activity.'
    },
    {
        'name': 'circular_flow',
        'check': lambda graph: detect_circular_pattern(graph),
        'severity': 'high',
        'description': 'Circular transaction pattern detected (A→B→A)',
        'recommendation': 'This pattern may indicate wash trading. Explain legitimate reason.'
    },
    {
        'name': 'staking_unreported',
        'check': lambda tx: tx['type'] == 'staking_reward' and tx['value_eur'] > 0,
        'severity': 'medium',
        'description': 'Staking rewards detected',
        'recommendation': 'Staking rewards are taxable income. Include in declaration.'
    },
    {
        'name': 'nft_undeclared',
        'check': lambda tx: tx['type'] == 'nft_sale' and tx['value_eur'] > 1000,
        'severity': 'medium',
        'description': 'NFT sale detected',
        'recommendation': 'NFT sales are capital gains events. Document cost basis.'
    },
    {
        'name': 'defi_yield_unreported',
        'check': lambda tx: tx['type'] in ['defi_withdrawal'] and tx['profit_eur'] > 0,
        'severity': 'medium',
        'description': 'DeFi yield detected',
        'recommendation': 'DeFi yields are taxable. Calculate and report gains.'
    }
]

def detect_red_flags(scan_results):
    """
    Run all red flag rules on scan results
    """
    detected_flags = []
    
    for rule in RED_FLAG_RULES:
        # Check rule against transactions
        for tx in scan_results['transactions']:
            if rule['check'](tx):
                flag = {
                    'type': rule['name'],
                    'severity': rule['severity'],
                    'transaction': tx,
                    'description': rule['description'],
                    'recommendation': rule['recommendation']
                }
                detected_flags.append(flag)
    
    return detected_flags
```

---

## 🌐 SCANNING MULTI-DEGRÉS

### Degré 1 : Direct Transactions

**Ce qui est scanné :**
- Toutes transactions FROM wallet scanné
- Toutes transactions TO wallet scanné
- Interactions smart contracts directes
- Tokens transfers (ERC-20, ERC-721)

```python
def scan_degree_1(wallet_address, chain, start_date, end_date):
    """
    Scan direct transactions (degree 1)
    """
    
    transactions = []
    
    # 1. Normal transactions
    normal_txs = fetch_transactions(wallet_address, chain, start_date, end_date)
    transactions.extend(normal_txs)
    
    # 2. Internal transactions
    internal_txs = fetch_internal_transactions(wallet_address, chain)
    transactions.extend(internal_txs)
    
    # 3. Token transfers
    token_txs = fetch_token_transfers(wallet_address, chain)
    transactions.extend(token_txs)
    
    # 4. NFT transfers
    nft_txs = fetch_nft_transfers(wallet_address, chain)
    transactions.extend(nft_txs)
    
    # Deduplicate and sort
    transactions = deduplicate_by_hash(transactions)
    transactions.sort(key=lambda x: x['timestamp'])
    
    return transactions
```

---

### Degré 2 : Indirect Relationships

**Ce qui est scanné :**
- Pour chaque destination de degré 1 → scan LEURS transactions
- Identification patterns (circular, split, aggregation)
- Flow tracing (où va l'argent)

```python
def scan_degree_2(wallet_address, degree_1_transactions, chain):
    """
    Scan indirect transactions (degree 2)
    
    Logic:
    1. Extract all destination addresses from degree 1
    2. For each destination, fetch THEIR transactions
    3. Analyze flows and patterns
    4. Limit to reasonable timeframe (±7 days from original tx)
    """
    
    degree_2_data = []
    intermediate_wallets = set()
    
    # Extract unique destinations from degree 1
    for tx in degree_1_transactions:
        if tx['from'].lower() == wallet_address.lower():
            intermediate_wallets.add(tx['to'].lower())
        elif tx['to'].lower() == wallet_address.lower():
            intermediate_wallets.add(tx['from'].lower())
    
    print(f"Found {len(intermediate_wallets)} intermediate wallets to scan...")
    
    # Limit to avoid API overload (max 50 wallets)
    intermediate_wallets = list(intermediate_wallets)[:50]
    
    for intermediate in intermediate_wallets:
        # Skip known exchanges/contracts (too many txs)
        if intermediate in KNOWN_EXCHANGES or intermediate in KNOWN_CONTRACTS:
            continue
        
        # Fetch transactions for intermediate wallet
        # Limited timeframe to reduce load
        intermediate_txs = fetch_transactions(
            intermediate,
            chain,
            start_date=None,  # Use original tx dates ±7 days
            end_date=None,
            limit=100  # Max 100 txs per intermediate
        )
        
        # Analyze where funds went
        for tx in intermediate_txs:
            if tx['from'].lower() == intermediate.lower():
                # Money leaving intermediate wallet
                degree_2_data.append({
                    'source': wallet_address,
                    'intermediate': intermediate,
                    'destination': tx['to'],
                    'value': tx['value'],
                    'value_eur': tx['value_eur'],
                    'timestamp': tx['timestamp'],
                    'relationship': determine_relationship_type(tx)
                })
    
    return degree_2_data
```

---

### Pattern Detection (Degré 2)

```python
def detect_patterns_degree_2(degree_2_data, original_wallet):
    """
    Detect suspicious patterns in degree 2 relationships
    """
    
    patterns = []
    
    # Pattern 1: Circular flow (A → B → A)
    circular = [
        d for d in degree_2_data 
        if d['destination'].lower() == original_wallet.lower()
    ]
    
    if circular:
        patterns.append({
            'type': 'circular_flow',
            'severity': 'high',
            'description': f'Detected {len(circular)} circular transactions (funds returned to origin)',
            'transactions': circular,
            'recommendation': 'Circular flows may indicate wash trading or artificial volume. Prepare explanation.'
        })
    
    # Pattern 2: Split flow (A → B → {C, D, E, ...})
    intermediate_destinations = {}
    for d in degree_2_data:
        if d['intermediate'] not in intermediate_destinations:
            intermediate_destinations[d['intermediate']] = []
        intermediate_destinations[d['intermediate']].append(d['destination'])
    
    for intermediate, destinations in intermediate_destinations.items():
        if len(set(destinations)) > 5:  # Split to >5 different addresses
            patterns.append({
                'type': 'split_flow',
                'severity': 'medium',
                'description': f'Funds split from {intermediate} to {len(set(destinations))} different addresses',
                'recommendation': 'Document reason for fund distribution.'
            })
    
    # Pattern 3: Aggregation (multiple sources → A)
    # ... similar logic
    
    return patterns
```

---

### Visualization Graph Data

```python
def build_graph_visualization(degree_1_txs, degree_2_data, original_wallet):
    """
    Build data structure for graph visualization
    
    Returns: NetworkX-compatible graph or D3.js format
    """
    
    nodes = set([original_wallet])
    edges = []
    
    # Add degree 1 relationships
    for tx in degree_1_txs:
        nodes.add(tx['from'])
        nodes.add(tx['to'])
        edges.append({
            'source': tx['from'],
            'target': tx['to'],
            'value': tx['value_eur'],
            'degree': 1,
            'tx_hash': tx['hash']
        })
    
    # Add degree 2 relationships
    for d in degree_2_data:
        nodes.add(d['intermediate'])
        nodes.add(d['destination'])
        edges.append({
            'source': d['intermediate'],
            'target': d['destination'],
            'value': d['value_eur'],
            'degree': 2
        })
    
    # Convert to graph format
    graph = {
        'nodes': [{'id': node, 'label': node[:10] + '...'} for node in nodes],
        'edges': edges
    }
    
    return graph
```

---

## 📁 STRUCTURE DU CODE

```
dac8-vision/
├── key.json                    # Google Sheets credentials
├── .env                        # Environment variables
├── requirements.txt
├── README.md
├── app.py                      # Streamlit app (main entry)
├── config.py
├── models/
│   ├── __init__.py
│   ├── database.py            # Google Sheets interface
│   ├── blockchain.py          # Transaction fetching
│   └── pricing.py             # Historical prices
├── services/
│   ├── __init__.py
│   ├── scanner.py             # Main scanning logic
│   ├── analyzer.py            # DAC8 compliance analysis
│   ├── pattern_detector.py   # Degree 2 pattern detection
│   └── report_generator.py   # PDF/CSV exports
├── utils/
│   ├── __init__.py
│   ├── helpers.py
│   └── constants.py           # Known addresses, contracts
└── static/
    ├── templates/
    │   └── report_template.html
    └── css/
        └── style.css
```

---

### requirements.txt

```txt
streamlit==1.29.0
gspread==5.12.0
oauth2client==4.1.3
requests==2.31.0
pandas==2.1.4
reportlab==4.0.7
plotly==5.18.0
python-dotenv==1.0.0
web3==6.11.3
eth-utils==2.3.1
```

---

### .env Template

```bash
# Google Sheets
GOOGLE_SHEET_NAME=DAC8 Vision Database

# Blockchain APIs
ETHERSCAN_API_KEY=your_key
POLYGONSCAN_API_KEY=your_key
BSCSCAN_API_KEY=your_key
ARBISCAN_API_KEY=your_key
MORALIS_API_KEY=your_key

# Price APIs
COINGECKO_API_KEY=optional
CRYPTOCOMPARE_API_KEY=optional

# Report Settings
REPORT_LOGO_URL=https://your-logo.png
REPORT_FOOTER_TEXT=DAC8 Vision Compliance Report
```

---

## 🖥️ INTERFACE UTILISATEUR (STREAMLIT)

### app.py (Main Interface)

```python
import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
from services.scanner import Scanner
from services.report_generator import generate_pdf_report

# Page config
st.set_page_config(
    page_title="DAC8 Vision - Crypto Tax Compliance",
    page_icon="🔍",
    layout="wide"
)

# Title
st.title("🔍 DAC8 Vision")
st.markdown("**Outil d'analyse de conformité fiscale crypto selon directive DAC8**")

# Sidebar - Scan Configuration
st.sidebar.header("Configuration du Scan")

wallet_address = st.sidebar.text_input(
    "Adresse Wallet",
    placeholder="0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb",
    help="Entrez l'adresse Ethereum à analyser"
)

chain = st.sidebar.selectbox(
    "Blockchain",
    ["ethereum", "polygon", "bsc", "arbitrum", "all"],
    help="Sélectionnez la blockchain à scanner"
)

# Date range
col1, col2 = st.sidebar.columns(2)
with col1:
    start_date = st.date_input(
        "Date début",
        value=datetime(2024, 1, 1),
        max_value=datetime.now()
    )
with col2:
    end_date = st.date_input(
        "Date fin",
        value=datetime.now(),
        max_value=datetime.now()
    )

scan_depth = st.sidebar.slider(
    "Profondeur du scan",
    min_value=1,
    max_value=2,
    value=1,
    help="Degré 1: transactions directes | Degré 2: relations indirectes"
)

# Scan button
if st.sidebar.button("🔍 Lancer le scan", type="primary"):
    if not wallet_address:
        st.error("Veuillez entrer une adresse wallet")
    else:
        with st.spinner(f"Scan en cours (profondeur {scan_depth})... Cela peut prendre quelques minutes."):
            # Run scan
            scanner = Scanner()
            results = scanner.scan_wallet(
                wallet_address,
                chain,
                start_date,
                end_date,
                scan_depth
            )
            
            # Store in session state
            st.session_state['scan_results'] = results
            st.success("✅ Scan terminé!")

# Main content
if 'scan_results' in st.session_state:
    results = st.session_state['scan_results']
    
    # === OVERVIEW SECTION ===
    st.header("📊 Vue d'ensemble")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Transactions totales",
            results['total_transactions'],
            help="Nombre total de transactions détectées"
        )
    
    with col2:
        st.metric(
            "Transactions reportables",
            results['reportable_transactions'],
            help="Transactions devant être déclarées selon DAC8"
        )
    
    with col3:
        compliance_score = results['compliance_score']
        score_color = "🟢" if compliance_score >= 75 else "🟠" if compliance_score >= 60 else "🔴"
        st.metric(
            "Score de conformité",
            f"{score_color} {compliance_score}/100",
            help="Score calculé selon critères DAC8"
        )
    
    with col4:
        risk_level = results['risk_level']
        risk_emoji = {
            'low': '🟢',
            'medium': '🟠',
            'high': '🔴',
            'critical': '⚫'
        }
        st.metric(
            "Niveau de risque",
            f"{risk_emoji.get(risk_level, '❓')} {risk_level.upper()}",
            help="Niveau de risque fiscal global"
        )
    
    # === FINANCIAL SUMMARY ===
    st.header("💰 Résumé financier")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Acquisitions & Disposals")
        summary_df = pd.DataFrame({
            'Type': ['Achats (Acquisitions)', 'Ventes (Disposals)', 'Transferts sortants', 'Transferts entrants'],
            'Montant (EUR)': [
                f"{results['total_acquisitions_eur']:,.2f}",
                f"{results['total_disposals_eur']:,.2f}",
                f"{results['total_transfers_out_eur']:,.2f}",
                f"{results['total_transfers_in_eur']:,.2f}"
            ]
        })
        st.dataframe(summary_df, use_container_width=True, hide_index=True)
    
    with col2:
        st.subheader("Revenus & Gains")
        income_df = pd.DataFrame({
            'Type': ['Staking Rewards', 'DeFi Yields', 'Airdrops', 'Capital Gains'],
            'Montant (EUR)': [
                f"{results.get('staking_rewards_eur', 0):,.2f}",
                f"{results.get('defi_yields_eur', 0):,.2f}",
                f"{results.get('airdrops_eur', 0):,.2f}",
                f"{results.get('capital_gains_eur', 0):,.2f}"
            ]
        })
        st.dataframe(income_df, use_container_width=True, hide_index=True)
    
    # === RED FLAGS SECTION ===
    if results['red_flags']:
        st.header("🚨 Drapeaux rouges détectés")
        
        for flag in results['red_flags']:
            severity_color = {
                'low': 'blue',
                'medium': 'orange',
                'high': 'red',
                'critical': 'violet'
            }.get(flag['severity'], 'gray')
            
            with st.expander(f":{severity_color}[{flag['severity'].upper()}] {flag['type']}", expanded=(flag['severity'] in ['high', 'critical'])):
                st.markdown(f"**Description:** {flag['description']}")
                st.markdown(f"**Transaction:** `{flag['tx_hash']}`")
                st.markdown(f"**💡 Recommandation:** {flag['recommendation']}")
    else:
        st.success("✅ Aucun drapeau rouge détecté")
    
    # === TRANSACTIONS TABLE ===
    st.header("📋 Liste des transactions")
    
    # Filters
    col1, col2, col3 = st.columns(3)
    with col1:
        filter_type = st.multiselect(
            "Type de transaction",
            options=list(set([tx['tx_type'] for tx in results['transactions']])),
            default=None
        )
    with col2:
        filter_reportable = st.selectbox(
            "Statut DAC8",
            ["Toutes", "Reportables uniquement", "Non-reportables"],
            index=0
        )
    with col3:
        filter_risk = st.multiselect(
            "Niveau de risque",
            ["none", "low", "medium", "high", "critical"],
            default=None
        )
    
    # Apply filters
    filtered_txs = results['transactions']
    if filter_type:
        filtered_txs = [tx for tx in filtered_txs if tx['tx_type'] in filter_type]
    if filter_reportable == "Reportables uniquement":
        filtered_txs = [tx for tx in filtered_txs if tx['dac8_reportable']]
    elif filter_reportable == "Non-reportables":
        filtered_txs = [tx for tx in filtered_txs if not tx['dac8_reportable']]
    if filter_risk:
        filtered_txs = [tx for tx in filtered_txs if tx['risk_flag'] in filter_risk]
    
    # Convert to DataFrame
    tx_df = pd.DataFrame(filtered_txs)
    
    # Format columns
    if not tx_df.empty:
        tx_df['timestamp'] = pd.to_datetime(tx_df['timestamp']).dt.strftime('%Y-%m-%d %H:%M')
        tx_df['value_eur'] = tx_df['value_eur'].apply(lambda x: f"{x:,.2f} €")
        
        # Display table
        st.dataframe(
            tx_df[[
                'timestamp', 'tx_type', 'from_address', 'to_address',
                'value', 'token', 'value_eur', 'dac8_reportable', 'risk_flag'
            ]],
            use_container_width=True,
            hide_index=True,
            column_config={
                "timestamp": "Date",
                "tx_type": "Type",
                "from_address": st.column_config.TextColumn("From", width="small"),
                "to_address": st.column_config.TextColumn("To", width="small"),
                "value": "Montant",
                "token": "Token",
                "value_eur": "Valeur EUR",
                "dac8_reportable": st.column_config.CheckboxColumn("DAC8"),
                "risk_flag": st.column_config.TextColumn("Risque", width="small")
            }
        )
    else:
        st.info("Aucune transaction ne correspond aux filtres sélectionnés")
    
    # === DEGREE 2 ANALYSIS (if applicable) ===
    if scan_depth == 2 and results.get('degree_2_data'):
        st.header("🕸️ Analyse Degré 2 (Relations indirectes)")
        
        st.markdown("""
        Cette section montre où vos fonds ont été transférés **après** avoir quitté votre wallet.
        Utile pour identifier des patterns suspects ou des flux d'argent complexes.
        """)
        
        # Patterns detected
        if results.get('patterns_detected'):
            st.subheader("⚠️ Patterns détectés")
            for pattern in results['patterns_detected']:
                with st.expander(f"{pattern['type']} - {pattern['severity']}"):
                    st.markdown(pattern['description'])
                    st.markdown(f"**Recommandation:** {pattern['recommendation']}")
        
        # Graph visualization
        st.subheader("📊 Graphe des relations")
        # TODO: Implement graph visualization with Plotly or NetworkX
        st.info("Visualisation du graphe à implémenter (Plotly Network Graph)")
    
    # === EXPORT SECTION ===
    st.header("📥 Export & Rapports")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("📄 Générer rapport PDF", type="primary"):
            with st.spinner("Génération du rapport PDF..."):
                pdf_file = generate_pdf_report(results)
                
                with open(pdf_file, "rb") as f:
                    st.download_button(
                        label="⬇️ Télécharger le rapport PDF",
                        data=f,
                        file_name=f"dac8_report_{wallet_address[:10]}_{datetime.now().strftime('%Y%m%d')}.pdf",
                        mime="application/pdf"
                    )
    
    with col2:
        if st.button("📊 Exporter CSV"):
            csv = tx_df.to_csv(index=False)
            st.download_button(
                label="⬇️ Télécharger transactions CSV",
                data=csv,
                file_name=f"transactions_{wallet_address[:10]}_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv"
            )

else:
    # No scan yet - show instructions
    st.info("""
    👈 **Commencez par configurer votre scan dans la barre latérale**
    
    ### Comment utiliser DAC8 Vision :
    
    1. **Entrez votre adresse wallet** Ethereum (0x...)
    2. **Sélectionnez la blockchain** à analyser
    3. **Choisissez la période** à scanner (2024-2025 recommandé pour DAC8)
    4. **Définissez la profondeur** :
       - Degré 1 : Vos transactions directes uniquement
       - Degré 2 : Inclut où vos fonds ont été transférés ensuite
    5. **Lancez le scan** et consultez le rapport détaillé
    
    ### ⚠️ Points d'attention DAC8 :
    
    - **Toutes les transactions crypto sont reportables** (même wallet-to-wallet)
    - **Staking rewards = revenu imposable**
    - **DeFi yields = gains en capital**
    - **Mixers (Tornado Cash) = red flag majeur**
    - **Transactions >10K EUR** nécessitent documentation
    
    ### 🔐 Confidentialité :
    
    - Aucune donnée n'est stockée sur nos serveurs
    - Analyse effectuée en temps réel via APIs publiques
    - Vous pouvez exporter et supprimer vos données à tout moment
    """)

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: gray; font-size: 12px;'>
DAC8 Vision v1.0 | Conforme directive EU 2023/2226<br>
⚠️ Cet outil est informatif. Consultez un expert fiscal pour conseil personnalisé.
</div>
""", unsafe_allow_html=True)
```

---

## 🚀 DÉPLOIEMENT

### Streamlit Cloud (Recommandé - Le Plus Simple)

**Avantages** :
- Gratuit
- Git-based deployment
- Facile à configurer
- Parfait pour Streamlit apps

**Steps** :
1. Push code sur GitHub (repo public ou private)
2. Aller sur streamlit.io/cloud
3. Connect GitHub repo
4. Add secrets (dans dashboard) :
   ```toml
   # .streamlit/secrets.toml format
   ETHERSCAN_API_KEY = "your_key"
   GOOGLE_SHEET_NAME = "DAC8 Vision Database"
   # ... autres secrets
   ```
5. Deploy automatique

---

## ✅ CHECKLIST DE DÉVELOPPEMENT

### Phase 1 : Setup & Core (Jour 1-2)
- [ ] Google Sheets setup avec 6 feuilles
- [ ] key.json configuration
- [ ] Install dependencies
- [ ] Test Etherscan API
- [ ] Test Moralis API
- [ ] Test CoinGecko pricing API
- [ ] Implement database.py

### Phase 2 : Scanner (Jour 3-4)
- [ ] Implement transaction fetching (degree 1)
- [ ] Implement price resolution
- [ ] Test avec real wallet address
- [ ] Cache pricing data
- [ ] Error handling & retries

### Phase 3 : Analysis (Jour 5-6)
- [ ] Implement DAC8 analyzer
- [ ] Transaction categorization
- [ ] Red flag detection
- [ ] Compliance score calculation
- [ ] Test analysis logic

### Phase 4 : Degree 2 (Jour 7-8)
- [ ] Implement degree 2 scanner
- [ ] Pattern detection (circular, split, etc)
- [ ] Graph building
- [ ] Optimize performance (API limits)

### Phase 5 : UI (Jour 9-10)
- [ ] Build Streamlit interface
- [ ] Dashboard overview
- [ ] Transaction table with filters
- [ ] Red flags display
- [ ] Degree 2 visualization

### Phase 6 : Reports (Jour 11-12)
- [ ] PDF report generation
- [ ] CSV export
- [ ] Report templates
- [ ] Styling

### Phase 7 : Testing & Deploy (Jour 13-14)
- [ ] Test avec plusieurs wallets
- [ ] Test edge cases
- [ ] Performance optimization
- [ ] Deploy to Streamlit Cloud
- [ ] Documentation finale

---

## 📚 RESSOURCES

- [DAC8 Official EU Directive](https://taxation-customs.ec.europa.eu/taxation/tax-transparency-cooperation/administrative-co-operation-and-mutual-assistance/directive-administrative-cooperation-dac/dac8_en)
- [Etherscan API Docs](https://docs.etherscan.io/)
- [Moralis API Docs](https://docs.moralis.io/)
- [CoinGecko API Docs](https://www.coingecko.com/en/api/documentation)
- [Streamlit Docs](https://docs.streamlit.io/)

---

**Build time estimate : 14 jours** (2 semaines développement intensif)

**Prêt à construire un outil qui aide les gens à rester compliant avec DAC8 ? Let's go ! 🚀**