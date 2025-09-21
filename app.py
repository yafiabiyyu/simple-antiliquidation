import streamlit as st

st.set_page_config(layout="wide")
st.header("Kalkulator Posisi & Manajemen Risiko")

# --- Input Section ---
col1, col2 = st.columns(2)

with col1:
    st.subheader("Parameter Posisi")
    option = st.selectbox(
        "Tipe Posisi (Short atau Long)",
        ("long", "short"),
        help="Pilih 'long' jika Anda memprediksi harga akan naik, atau 'short' jika memprediksi harga akan turun."
    )
    total_asset = st.number_input("Total Modal (USD)", value=1000.0, min_value=0.0, help="Jumlah seluruh modal trading Anda dalam USD.")
    resiko = st.number_input("Risiko per Trade (%)", value=2.0, min_value=0.0, max_value=100.0, help="Persentase dari total modal yang siap Anda risikokan dalam satu posisi.")

with col2:
    st.subheader("Level Harga")
    entry = st.number_input("Harga Entry (USD)", value=0.0, format="%.4f", help="Harga di mana Anda akan membuka posisi.")
    sl = st.number_input("Harga Stop Loss (USD)", value=0.0, format="%.4f", help="Harga di mana posisi akan ditutup untuk membatasi kerugian.")
    tp = st.number_input("Harga Take Profit (USD)", value=0.0, format="%.4f", help="Harga di mana posisi akan ditutup untuk mengambil keuntungan.")


# --- Calculation Section ---
st.divider()
st.subheader("Hasil Perhitungan")

if entry > 0 and sl > 0:
    distance_to_stop = 0.0
    distance_to_target = 0.0

    # Calculate distances based on position type
    if option == "short":
        if sl <= entry:
            st.error("Untuk posisi 'short', harga Stop Loss (SL) harus lebih tinggi dari harga Entry.")
            distance_to_stop = -1 # Invalid
        else:
            distance_to_stop = sl - entry
            if tp < entry:
                distance_to_target = entry - tp
            else:
                distance_to_target = 0

    elif option == "long":
        if sl >= entry:
            st.error("Untuk posisi 'long', harga Stop Loss (SL) harus lebih rendah dari harga Entry.")
            distance_to_stop = -1 # Invalid
        else:
            distance_to_stop = entry - sl
            if tp > entry:
                distance_to_target = tp - entry
            else:
                distance_to_target = 0

    if distance_to_stop > 0:
        # 1. Risk Amount in USD
        risk_amount = (total_asset / 100) * resiko

        # 2. Position Margin
        position_margin = (distance_to_stop / entry) * 100

        # 3. Position Size in USD
        position_size = (risk_amount / position_margin) * 100

        # 4. Laverage
        laverage = position_size / risk_amount

        # 5. Risk Reward Ratio
        return_risk = 0
        if distance_to_stop > 0 and distance_to_target > 0:
            return_risk = distance_to_target / distance_to_stop
        
        res_col1, res_col2, res_col3, res_col4, res_col5 = st.columns(5)
        with res_col1:
            st.metric(label="Risiko (USD)", value=f"${risk_amount:,.2f}", help="Jumlah uang yang akan hilang jika harga menyentuh Stop Loss.")
        
        with res_col2:
            st.metric(label="Ukuran Posisi (USD)", value=f"${position_size:,.2f}", help="Total nilai posisi yang harus Anda buka (termasuk leverage jika ada).")
        
        with res_col3:
            st.metric(label="Margin Posisi (%)", value=f"{position_margin:.2f}%", help="Persentase dari harga entry yang harus Anda miliki untuk membuka posisi.")
        
        with res_col4:
            st.metric(label="Leverage", value=f"{laverage:.2f}x", help="Rasio antara ukuran posisi dan risiko yang diambil. Target ideal biasanya antara 1x hingga 5x.")

        with res_col5:
            st.metric(label="Risk/Reward Ratio", value=f"{return_risk:.2f}" if return_risk > 0 else "N/A", help="Perbandingan antara potensi keuntungan dan potensi kerugian. Target ideal > 1:2.")

    elif distance_to_stop == 0:
        st.warning("Harga Entry dan Stop Loss tidak boleh sama.")
    
else:
    st.info("Silakan masukkan Harga Entry dan Stop Loss untuk memulai perhitungan.")