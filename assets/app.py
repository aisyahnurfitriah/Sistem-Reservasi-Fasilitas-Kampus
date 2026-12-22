import streamlit as st
from logika import (
    buat_reservasi,
    kembalikan_pinjaman,
    batalkan_reservasi,
    hitung_statistik,
)


class FasilitasKampus:
    def __init__(self, id_fasilitas, nama, kategori, kapasitas, status="Tersedia"):
        self.id_fasilitas = id_fasilitas
        self.nama = nama
        self.kategori = kategori
        self.kapasitas = kapasitas
        self.status = status

    def ubah_status(self, status_baru):
        self.status = status_baru


st.set_page_config(page_title="Reservasi Fasilitas Kampus", layout="wide")

if "fasilitas" not in st.session_state:
    st.session_state.fasilitas = [
        FasilitasKampus("LAB-01", "Laboratorium Komputer 1", "Laboratorium", 40),
        FasilitasKampus("LAB-02", "Laboratorium Komputer 2", "Laboratorium", 30),
        FasilitasKampus("AUD-01", "Auditorium Utama", "Auditorium", 300),
        FasilitasKampus("RPT-01", "Ruang Rapat 1", "Ruang Rapat", 15),
        FasilitasKampus("LAP-01", "Lapangan Basket", "Olahraga", 50),
    ]
if "reservasi" not in st.session_state:
    st.session_state.reservasi = []

fasilitas = st.session_state.fasilitas
reservasi = st.session_state.reservasi

st.title("Sistem Reservasi Fasilitas Kampus")

pesan = st.session_state.pop("pesan", None)
if pesan:
    jenis, isi = pesan
    getattr(st, jenis)(isi)

tab1, tab2, tab3, tab4 = st.tabs(
    ["Dashboard", "Buat Reservasi", "Daftar Reservasi", "Fasilitas"]
)

# ---------- Dashboard ----------
with tab1:
    s = hitung_statistik(fasilitas, reservasi)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Aset", s["total_aset"])
    c2.metric("Tersedia", s["unit_tersedia"])
    c3.metric("Dipinjam", s["unit_terpinjam"])
    c4.metric("Ketersediaan", f"{s['persentase_ketersediaan']}%")

    c5, c6, c7, c8 = st.columns(4)
    c5.metric("Total Reservasi", s["total_reservasi"])
    c6.metric("Aktif", s["reservasi_aktif"])
    c7.metric("Selesai", s["reservasi_selesai"])
    c8.metric("Dibatalkan", s["reservasi_dibatalkan"])

    st.write(f"Fasilitas terpopuler: **{s['fasilitas_terpopuler']}**")

# ---------- Buat Reservasi ----------
with tab2:
    st.subheader("Buat Reservasi Baru")
    nama = st.text_input("Nama peminjam")
    pilihan = {f"{f.id_fasilitas} - {f.nama}": f.id_fasilitas for f in fasilitas}
    label = st.selectbox("Fasilitas", list(pilihan.keys()))
    tanggal = st.date_input("Tanggal")
    col_a, col_b = st.columns(2)
    jam_mulai = col_a.time_input("Jam mulai", value=None, step=900)
    jam_selesai = col_b.time_input("Jam selesai", value=None, step=900)
    st.caption("Jam operasional 07:00 - 21:00.")

    if st.button("Reservasi", type="primary"):
        if jam_mulai is None or jam_selesai is None:
            st.error("Jam mulai dan jam selesai harus diisi.")
        else:
            try:
                tiket = buat_reservasi(
                    nama, pilihan[label], tanggal, jam_mulai, jam_selesai,
                    fasilitas, reservasi,
                )
                st.session_state.pesan = (
                    "success",
                    f"Reservasi {tiket['id_reservasi']} berhasil dibuat.",
                )
                st.rerun()
            except ValueError as e:
                st.error(str(e))

# ---------- Daftar Reservasi ----------
with tab3:
    st.subheader("Daftar Reservasi")
    if not reservasi:
        st.info("Belum ada reservasi.")
    else:
        st.dataframe(reservasi, width="stretch")

        aktif = [r["id_reservasi"] for r in reservasi if r["status_reservasi"] == "Aktif"]
        if aktif:
            st.subheader("Kelola Reservasi Aktif")
            pilih = st.selectbox("Pilih reservasi", aktif)
            k1, k2 = st.columns(2)
            if k1.button("Kembalikan (Selesai)"):
                kembalikan_pinjaman(pilih, reservasi, fasilitas)
                st.session_state.pesan = ("success", f"{pilih} ditandai Selesai.")
                st.rerun()
            if k2.button("Batalkan"):
                batalkan_reservasi(pilih, reservasi, fasilitas)
                st.session_state.pesan = ("warning", f"{pilih} dibatalkan.")
                st.rerun()

# ---------- Fasilitas ----------
with tab4:
    st.subheader("Daftar Fasilitas")
    st.dataframe(
        [
            {
                "ID": f.id_fasilitas,
                "Nama": f.nama,
                "Kategori": f.kategori,
                "Kapasitas": f.kapasitas,
                "Status": f.status,
            }
            for f in fasilitas
        ],
        width="stretch",
    )
