# Known Addresses and Contracts

# DEXs
KNOWN_EXCHANGES = {
    '0x7a250d5630b4cf539739df2c5dacb4c659f2488d': 'Uniswap V2 Router',
    '0xe592427a0aece92de3edee1f18e0157c05861564': 'Uniswap V3 Router',
    '0x1111111254eeb25477b68fb85ed929f73a960582': '1inch Router',
}

KNOWN_CONTRACTS = {
    # Staking
    '0x00000000219ab540356cbb839cbe05303d7705fa': 'ETH 2.0 Deposit',
    
    # Lending
    '0x7d2768de32b0b80b7a3454c06bdac94a69ddc7a9': 'Aave Lending Pool',
    '0x3d9819210a31b4961b30ef54be2aed79b9c9cd3b': 'Compound Comptroller',
    
    # Mixers (RED FLAG!)
    '0x722122df12d4e14e13ac3b6895a86e84145b6967': 'Tornado Cash 0.1 ETH',
    '0xd4b88df4d29f5cedd6857912842cff3b20c8cfa3': 'Tornado Cash 1 ETH',
    '0x910cbd523d972eb0a6f4cae4618ad62622b39dbf': 'Tornado Cash 10 ETH',
}

TORNADO_CASH_ADDRESSES = [addr for addr, name in KNOWN_CONTRACTS.items() if 'Tornado Cash' in name]

# Token IDs for Price APIs
TOKEN_IDS = {
    'ETH': 'ethereum',
    'BTC': 'bitcoin',
    'USDC': 'usd-coin',
    'USDT': 'tether',
    'DAI': 'dai',
    'MATIC': 'matic-network',
    'BNB': 'binancecoin',
}

