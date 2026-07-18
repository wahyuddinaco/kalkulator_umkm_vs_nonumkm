import streamlit as st
import math
import pandas as pd

def format_rupiah(angka):
    """Format angka integer/float menjadi string format mata uang Rupiah."""
    return f"Rp {int(angka):,}".replace(',', '.')

def hitung_pph_op_progresif(pkp):
    """
    Menghitung PPh Orang Pribadi berdasarkan tarif progresif Pasal 17 UU HPP.
    """
    if pkp <= 0:
        return 0
        
    pajak = 0
    sisa_pkp = pkp
    
    # Lapisan 1: 5% (0 - 60 Juta)
    if sisa_pkp > 0:
        lapis = min(sisa_pkp, 60_000_000)
        pajak += lapis * 0.05
        sisa_pkp -= lapis
        
    # Lapisan 2: 15% (60 Juta - 250 Juta)
    if sisa_pkp > 0:
        lapis = min(sisa_pkp, 190_000_000)
        pajak += lapis * 0.15
        sisa_pkp -= lapis
        
    # Lapisan 3: 25% (250 Juta - 500 Juta)
    if sisa_pkp > 0:
        lapis = min(sisa_pkp, 250_000_000)
        pajak += lapis * 0.25
        sisa_pkp -= lapis
        
    # Lapisan 4: 30% (500 Juta - 5 Miliar)
    if sisa_pkp > 0:
        lapis = min(sisa_pkp, 4_500_000_000)
        pajak += lapis * 0.30
        sisa_pkp -= lapis
        
    # Lapisan 5: 35% (> 5 Miliar)
    if sisa_pkp > 0:
        pajak += sisa_pkp * 0.35
        
    return pajak

def hitung_pph_badan_normal(omset, pkp):
    """
    Menghitung PPh Badan berdasarkan UU HPP dan Fasilitas Pasal 31E.
    """
    if pkp <= 0:
        return 0
        
    if omset <= 4_800_000_000:
        # Full fasilitas Pasal 31E (Diskon 50% dari 22% = 11%)
        return pkp * 0.11
    elif omset <= 50_000_000_000:
        # Proporsional
        pkp_fasilitas = math.floor((4_800_000_000 / omset) * pkp)
        pkp_non_fasilitas = pkp - pkp_fasilitas
        return (pkp_fasilitas * 0.11) + (pkp_non_fasilitas * 0.22)
    else:
        # Tanpa fasilitas
        return pkp * 0.22

def main():
    st.set_page_config(page_title="Kalkulator Pajak Komprehensif", page_icon="🧮", layout="wide")
    
    st.title("🧮 Kalkulator Efisiensi Pajak Tahunan Indonesia")
    st.markdown("Bandingkan beban pajak antara **UMKM** dan **Non-UMKM** untuk entitas **Orang Pribadi** maupun **Badan (PT/CV)** berdasarkan regulasi UU HPP & PP 55/2022.")
    
    st.divider()

    # Layout Input
    col_input1, col_input2 = st.columns(2)
    
    with col_input1:
        st.subheader("📝 Parameter Keuangan")
        omset = st.number_input("1. Peredaran Bruto (Omset) Tahunan", min_value=0, value=3000000000, step=10000000)
        hpp = st.number_input("2. Harga Pokok Penjualan (HPP)", min_value=0, value=2000000000, step=10000000)
        biaya = st.number_input("3. Biaya Operasional Tahunan", min_value=0, value=550000000, step=1000000)
        
    with col_input2:
        st.subheader("👤 Status Wajib Pajak")
        ptkp_options = {
            "TK/0 (Tidak Kawin, 0 Tanggungan) - Rp 54 Juta": 54_000_000,
            "K/0 (Kawin, 0 Tanggungan) - Rp 58,5 Juta": 58_500_000,
            "K/1 (Kawin, 1 Tanggungan) - Rp 63 Juta": 63_000_000,
            "K/2 (Kawin, 2 Tanggungan) - Rp 67,5 Juta": 67_500_000,
            "K/3 (Kawin, 3 Tanggungan) - Rp 72 Juta": 72_000_000
        }
        ptkp_choice = st.selectbox("Pilih Status PTKP (Untuk Orang Pribadi):", list(ptkp_options.keys()))
        ptkp = ptkp_options[ptkp_choice]
        
        # Kalkulasi Laba
        laba_kotor = omset - hpp
        laba_netto = laba_kotor - biaya
        margin_netto = (laba_netto / omset * 100) if omset > 0 else 0
        
        st.info(f"**Laba Kotor:** {format_rupiah(laba_kotor)}  \n**Laba Netto:** {format_rupiah(laba_netto)}  \n**Margin Bersih:** {margin_netto:.2f}%")

    if omset > 4_800_000_000:
        st.warning("⚠️ **PERINGATAN:** Omset melebihi Rp 4,8 Miliar. Secara regulasi, wajib pajak tidak diperbolehkan menggunakan skema PPh Final UMKM di tahun pajak berikutnya.")

    st.divider()

    # 1. OP UMKM
    dpp_op_umkm = max(0, omset - 500_000_000)
    pajak_op_umkm = dpp_op_umkm * 0.005

    # 2. OP Non-UMKM
    pkp_op_normal = max(0, laba_netto - ptkp)
    pajak_op_normal = hitung_pph_op_progresif(pkp_op_normal)

    # 3. Badan UMKM
    dpp_bdn_umkm = omset
    pajak_bdn_umkm = dpp_bdn_umkm * 0.005

    # 4. Badan Non-UMKM
    pkp_bdn_normal = max(0, laba_netto)
    pajak_bdn_normal = hitung_pph_badan_normal(omset, pkp_bdn_normal)

    st.subheader("📊 Ringkasan Beban Pajak")
    
    card1, card2, card3, card4 = st.columns(4)
    
    with card1:
        st.metric(label="Orang Pribadi (UMKM)", value=format_rupiah(pajak_op_umkm), delta="Tarif 0.5%", delta_color="off")
    with card2:
        st.metric(label="Orang Pribadi (Normal)", value=format_rupiah(pajak_op_normal), delta="Tarif Progresif", delta_color="off")
    with card3:
        st.metric(label="Badan/PT (UMKM)", value=format_rupiah(pajak_bdn_umkm), delta="Tarif 0.5%", delta_color="off")
    with card4:
        st.metric(label="Badan/PT (Normal)", value=format_rupiah(pajak_bdn_normal), delta="Tarif Ps. 31E", delta_color="off")

    st.subheader("📋 Tabel Rincian Analisis")
    
    def get_pct(tax):
        if laba_netto <= 0: return "0.00%"
        return f"{(tax / laba_netto * 100):.2f}%"

    data = {
        "Skema Pajak": ["Orang Pribadi (UMKM)", "Orang Pribadi (Non-UMKM)", "Badan PT/CV (UMKM)", "Badan PT/CV (Non-UMKM)"],
        "Dasar Pengenaan Pajak (DPP)": [format_rupiah(dpp_op_umkm), format_rupiah(pkp_op_normal), format_rupiah(dpp_bdn_umkm), format_rupiah(pkp_bdn_normal)],
        "PPh Terutang": [format_rupiah(pajak_op_umkm), format_rupiah(pajak_op_normal), format_rupiah(pajak_bdn_umkm), format_rupiah(pajak_bdn_normal)],
        "% Beban thd Laba Bersih": [get_pct(pajak_op_umkm), get_pct(pajak_op_normal), get_pct(pajak_bdn_umkm), get_pct(pajak_bdn_normal)],
        "Sisa Laba Bersih": [format_rupiah(laba_netto - pajak_op_umkm), format_rupiah(laba_netto - pajak_op_normal), format_rupiah(laba_netto - pajak_bdn_umkm), format_rupiah(laba_netto - pajak_bdn_normal)]
    }
    
    df = pd.DataFrame(data)
    # Gunakan st.dataframe agar tabel responsif dan bagus
    st.dataframe(df, use_container_width=True, hide_index=True)

    pajak_list = [
        ("Orang Pribadi (UMKM)", pajak_op_umkm),
        ("Orang Pribadi (Non-UMKM)", pajak_op_normal),
        ("Badan PT/CV (UMKM)", pajak_bdn_umkm),
        ("Badan PT/CV (Non-UMKM)", pajak_bdn_normal)
    ]
    pajak_list.sort(key=lambda x: x[1])
    
    terbaik = pajak_list[0]
    st.success(f"💡 **KESIMPULAN:** Secara beban pajak, skema paling efisien untuk kondisi keuangan di atas adalah **{terbaik[0]}** dengan PPh terutang sebesar **{format_rupiah(terbaik[1])}**.")

if __name__ == "__main__":
    main()
