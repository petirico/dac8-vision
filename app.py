import streamlit as st
import pandas as pd
from datetime import datetime
from services.scanner import Scanner
from services.report_generator import generate_pdf_report
import config

# Page config
st.set_page_config(
    page_title="DAC8 Vision - Crypto Tax Compliance",
    page_icon="🔍",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .metric-card {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .stApp {
        max-width: 1200px;
        margin: 0 auto;
    }
</style>
""", unsafe_allow_html=True)

def main():
    # Title
    st.title("🔍 DAC8 Vision")
    st.markdown("**Outil d'analyse de conformité fiscale crypto selon directive DAC8**")
    
    if config.USE_MOCK_DATA:
        st.warning("⚠️ MODE DÉMO (MOCK DATA) ACTIVÉ - Les données affichées sont simulées.")

    # Sidebar - Scan Configuration
    st.sidebar.header("Configuration du Scan")

    wallet_address = st.sidebar.text_input(
        "Adresse Wallet",
        value="0xFF8A12C91F6E22e1fd5584A77ea273e6a224034C",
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
        if not wallet_address and not config.USE_MOCK_DATA:
             st.error("Veuillez entrer une adresse wallet")
        else:
            # In mock mode we can proceed even without real address if user leaves it empty, 
            # but better to force input or use default
            target_wallet = wallet_address if wallet_address else "0xMockWalletAddress..."
            
            with st.spinner(f"Scan en cours (profondeur {scan_depth})... Cela peut prendre quelques minutes."):
                # Run scan
                scanner = Scanner()
                results = scanner.scan_wallet(
                    target_wallet,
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
                results.get('total_transactions', 0),
                help="Nombre total de transactions détectées"
            )
        
        with col2:
            st.metric(
                "Transactions reportables",
                results.get('reportable_transactions', 0),
                help="Transactions devant être déclarées selon DAC8"
            )
        
        with col3:
            compliance_score = results.get('compliance_score', 0)
            score_color = "🟢" if compliance_score >= 75 else "🟠" if compliance_score >= 60 else "🔴"
            st.metric(
                "Score de conformité",
                f"{score_color} {compliance_score}/100",
                help="Score calculé selon critères DAC8"
            )
        
        with col4:
            risk_level = results.get('risk_level', 'unknown')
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
                    f"{results.get('total_acquisitions_eur', 0):,.2f}",
                    f"{results.get('total_disposals_eur', 0):,.2f}",
                    f"{results.get('total_transfers_out_eur', 0):,.2f}",
                    f"{results.get('total_transfers_in_eur', 0):,.2f}"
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
        if results.get('red_flags'):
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
                    st.markdown(f"**Transaction:** `{flag.get('tx_hash', 'N/A')}`")
                    st.markdown(f"**💡 Recommandation:** {flag['recommendation']}")
        else:
            st.success("✅ Aucun drapeau rouge détecté")
        
        # === TRANSACTIONS TABLE ===
        st.header("📋 Liste des transactions")
        
        # Filters
        txs = results.get('transactions', [])
        if txs:
            col1, col2, col3 = st.columns(3)
            with col1:
                filter_type = st.multiselect(
                    "Type de transaction",
                    options=list(set([tx['tx_type'] for tx in txs])),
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
            filtered_txs = txs
            if filter_type:
                filtered_txs = [tx for tx in filtered_txs if tx['tx_type'] in filter_type]
            if filter_reportable == "Reportables uniquement":
                filtered_txs = [tx for tx in filtered_txs if tx.get('dac8_reportable')]
            elif filter_reportable == "Non-reportables":
                filtered_txs = [tx for tx in filtered_txs if not tx.get('dac8_reportable')]
            if filter_risk:
                filtered_txs = [tx for tx in filtered_txs if tx.get('risk_flag') in filter_risk]
            
            # Convert to DataFrame
            tx_df = pd.DataFrame(filtered_txs)
            
            # Format columns
            if not tx_df.empty:
                # Check if timestamp column exists and convert
                if 'timestamp' in tx_df.columns:
                    tx_df['timestamp'] = pd.to_datetime(tx_df['timestamp']).dt.strftime('%Y-%m-%d %H:%M')
                
                if 'value_eur' in tx_df.columns:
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
        else:
            st.info("Aucune transaction trouvée.")
        
from utils.graph_viz import create_network_graph

# ... (previous code)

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
            
            # Generate Graph
            wallet_address = results.get('wallet_address', 'Unknown')
            fig = create_network_graph(results['degree_2_data'], wallet_address)
            
            if fig:
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("Pas assez de données pour générer le graphe.")
        
        # === EXPORT SECTION ===
        st.header("📥 Export & Rapports")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("📄 Générer rapport PDF", type="primary"):
                with st.spinner("Génération du rapport PDF..."):
                    pdf_file = generate_pdf_report(results)
                    
                    # Mock PDF generation might return None if not implemented
                    if pdf_file:
                        with open(pdf_file, "rb") as f:
                            st.download_button(
                                label="⬇️ Télécharger le rapport PDF",
                                data=f,
                                file_name=f"dac8_report_{datetime.now().strftime('%Y%m%d')}.pdf",
                                mime="application/pdf"
                            )
                    else:
                         st.error("Erreur lors de la génération du PDF.")
        
        with col2:
            if st.button("📊 Exporter CSV"):
                if not tx_df.empty:
                    csv = tx_df.to_csv(index=False)
                    st.download_button(
                        label="⬇️ Télécharger transactions CSV",
                        data=csv,
                        file_name=f"transactions_{datetime.now().strftime('%Y%m%d')}.csv",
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
        """)

    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: gray; font-size: 12px;'>
    DAC8 Vision v1.0 | Conforme directive EU 2023/2226<br>
    ⚠️ Cet outil est informatif. Consultez un expert fiscal pour conseil personnalisé.
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()

