import streamlit as st
from streamlit_gsheets import GSheetsConnection
import pandas as pd
from datetime import datetime

st.set_page_config(page_title="Etsy Data Entry System", layout="centered")

# URL Google Sheets Anda (Ganti dengan link Google Sheets Anda sendiri)
GOOGLE_SHEET_URL = "https://docs.google.com/spreadsheets/d/1Y-1z_7K6AzBzurxnVhcz-Hth7Bda6uZzJTzb-C26ivc/edit?usp=sharing"

# --- SISTEM LOGIN KARYAWAN ---
# Anda bisa menambah atau mengganti akun karyawan di sini
AKUN_KARYAWAN = {
    "admin": "etsy123",
    "staf_toko": "masuketsy2026",
    "karyawan_entry": "semangatkerja"
}

if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False
    st.session_state["user_aktif"] = ""

if not st.session_state["logged_in"]:
    st.subheader("🔒 Login Karyawan - Sistem Data Entry Etsy")
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")
    
    if st.button("Masuk ke Aplikasi"):
        if username in AKUN_KARYAWAN and AKUN_KARYAWAN[username] == password:
            st.session_state["logged_in"] = True
            st.session_state["user_aktif"] = username
            st.success("Login Berhasil!")
            st.rerun()
        else:
            st.error("Username atau Password salah!")
else:
    # --- HALAMAN UTAMA APLIKASI setelah login ---
    st.sidebar.title(f"👤 User: {st.session_state['user_aktif'].upper()}")
    if st.sidebar.button("Log Out"):
        st.session_state["logged_in"] = False
        st.session_state["user_aktif"] = ""
        st.rerun()
        
    st.title("📝 Data Entry Pesanan Etsy")
    st.write("Silakan masukkan data sesuai dengan detail orderan buyer secara teliti.")
    
    # Inisialisasi koneksi ke Google Sheets
    try:
        conn = st.connection("gsheets", type=GSheetsConnection)
    except Exception as e:
        st.error("Gagal menyambungkan ke Database. Pastikan koneksi internet aktif.")

    with st.form("entry_form", clear_on_submit=True):
        tanggal = st.date_input("Tanggal Transaksi", datetime.now())
        order_id = st.text_input("Order ID / Nomor Pesanan")
        omzet = st.number_input("Omzet Bersih dari Etsy (setelah potongan fee Etsy)", min_value=0.0, step=1000.0)
        cogs = st.number_input("COGS / Modal Bahan & Produksi Produk", min_value=0.0, step=1000.0)
        
        st.write("---")
        st.markdown("**🚚 Rincian Biaya Logistik & Pengiriman:**")
        ongkir_lokal = st.number_input("Ongkir dari Rumah ke Ekspedisi (Bensin/Kurir Lokal)", min_value=0.0, step=1000.0)
        ongkir_intl = st.number_input("Ongkir Internasional (Ekspedisi ke Negara Buyer)", min_value=0.0, step=1000.0)
        
        submit_btn = st.form_submit_button("Kirim Data Ke Database")
        
    if submit_btn:
        if not order_id:
            st.error("Gagal: 'Order ID' wajib diisi agar tidak tertukar!")
        else:
            with st.spinner("Sedang memasukkan data ke Google Sheets pusat..."):
                # Hitung Otomatis di Sisi Sistem
                total_biaya = cogs + ongkir_lokal + ongkir_intl
                net_profit = omzet - total_biaya
                
                # Membaca data lama yang ada di sheet untuk ditumpuk
                try:
                    df_lama = conn.read(spreadsheet=GOOGLE_SHEET_URL, ttl=0)
                except:
                    df_lama = pd.DataFrame()
                
                # Data Baru yang diinput karyawan
                data_baru = pd.DataFrame([{
                    "Tanggal": tanggal.strftime("%Y-%m-%d"),
                    "OrderID": order_id,
                    "Omzet": omzet,
                    "COGS": cogs,
                    "Ongkir_Lokal": ongkir_lokal,
                    "Ongkir_Intl": ongkir_intl,
                    "Total_Biaya": total_biaya,
                    "Net_Profit": net_profit,
                    "Input_Oleh": st.session_state["user_aktif"]
                }])
                
                # Gabungkan data lama dan baru
                df_total = pd.concat([df_lama, data_baru], ignore_index=True)
                
                # Update/Tulis ulang kembali ke Google Sheets secara Real-time
                conn.update(spreadsheet=GOOGLE_SHEET_URL, data=df_total)
                
                st.success(f"Sukses! Data Order ID **{order_id}** telah dicatat oleh {st.session_state['user_aktif']}.")
