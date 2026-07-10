import streamlit as st
import pandas as pd
import os

# --- KONFIGURASI HALAMAN ---
st.set_page_config(page_title="Pencatatan Keuangan", page_icon="💸", layout="wide")

# --- NAMA FILE DATABASE ---
FILE_NAME = "data_keuangan.csv"

# --- FUNGSI LOAD & SAVE DATA ---
def load_data():
    """Membaca data dari file CSV jika ada, jika tidak buat DataFrame kosong."""
    if os.path.exists(FILE_NAME):
        return pd.read_csv(FILE_NAME)
    else:
        return pd.DataFrame(columns=["Tanggal", "Jenis", "Kategori", "Jumlah", "Keterangan"])

def save_data(df):
    """Menyimpan DataFrame ke dalam file CSV."""
    df.to_csv(FILE_NAME, index=False)

# Memuat data saat aplikasi berjalan
df = load_data()

# --- SIDEBAR MENU ---
st.sidebar.title("Navigasi")
menu = st.sidebar.radio("Pilih Halaman:", ["Dashboard", "Tambah Transaksi"])

st.sidebar.markdown("---")
st.sidebar.info("Aplikasi Pencatatan Keuangan Pribadi Sederhana menggunakan Streamlit.")

# --- HALAMAN: TAMBAH TRANSAKSI ---
if menu == "Tambah Transaksi":
    st.title("➕ Tambah Transaksi Baru")
    
    # Menggunakan form agar halaman tidak re-run setiap kali input diubah
    with st.form("form_transaksi", clear_on_submit=True):
        col1, col2 = st.columns(2)
        
        with col1:
            tanggal = st.date_input("Tanggal Transaksi")
            jenis = st.selectbox("Jenis Transaksi", ["Pemasukan", "Pengeluaran"])
        
        with col2:
            kategori = st.selectbox("Kategori", [
                "Gaji", "Makanan & Minuman", "Transportasi", 
                "Tagihan (Listrik/Air/Internet)", "Belanja", 
                "Hiburan", "Tabungan/Investasi", "Lainnya"
            ])
            jumlah = st.number_input("Jumlah (Rp)", min_value=0, step=5000)
            
        keterangan = st.text_input("Keterangan Tambahan (Opsional)")
        
        submit = st.form_submit_button("Simpan Transaksi")

        if submit:
            if jumlah <= 0:
                st.error("Jumlah transaksi harus lebih dari 0!")
            else:
                # Membuat data baru
                new_data = pd.DataFrame([{
                    "Tanggal": tanggal,
                    "Jenis": jenis,
                    "Kategori": kategori,
                    "Jumlah": jumlah,
                    "Keterangan": keterangan
                }])
                
                # Menggabungkan dan menyimpan data
                df = pd.concat([df, new_data], ignore_index=True)
                save_data(df)
                st.success("✅ Transaksi berhasil disimpan!")

# --- HALAMAN: DASHBOARD ---
elif menu == "Dashboard":
    st.title("📊 Dashboard Keuangan")
    
    if df.empty:
        st.warning("Belum ada data transaksi. Silakan tambahkan transaksi di menu 'Tambah Transaksi'.")
    else:
        # Menghitung metrik keuangan
        pemasukan = df[df["Jenis"] == "Pemasukan"]["Jumlah"].sum()
        pengeluaran = df[df["Jenis"] == "Pengeluaran"]["Jumlah"].sum()
        saldo = pemasukan - pengeluaran
        
        # Menampilkan metrik
        col1, col2, col3 = st.columns(3)
        col1.metric("Total Pemasukan", f"Rp {pemasukan:,.0f}")
        col2.metric("Total Pengeluaran", f"Rp {pengeluaran:,.0f}")
        col3.metric("Saldo Saat Ini", f"Rp {saldo:,.0f}")
        
        st.markdown("---")
        
        # Layout untuk Chart dan Tabel
        col_chart, col_table = st.columns([1, 1])
        
        with col_chart:
            st.subheader("📈 Pengeluaran per Kategori")
            df_pengeluaran = df[df["Jenis"] == "Pengeluaran"]
            
            if not df_pengeluaran.empty:
                # Kelompokkan data berdasarkan kategori
                kategori_pengeluaran = df_pengeluaran.groupby("Kategori")["Jumlah"].sum().reset_index()
                st.bar_chart(kategori_pengeluaran, x="Kategori", y="Jumlah", color="#ff4b4b")
            else:
                st.info("Belum ada data pengeluaran.")
                
        with col_table:
            st.subheader("📝 Riwayat Transaksi (Terbaru)")
            # Menampilkan dataframe dengan urutan terbaru di atas
            st.dataframe(
                df.sort_values(by="Tanggal", ascending=False).reset_index(drop=True), 
                use_container_width=True,
                height=350
            )