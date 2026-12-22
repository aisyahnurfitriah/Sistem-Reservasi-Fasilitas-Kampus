from datetime import date, time


def _ke_menit(waktu: time | int | float | str) -> int:
    """Mengonversi jam (time, int/float jam, atau 'HH:MM') ke total menit sejak 00:00."""
    if isinstance(waktu, time):
        return waktu.hour * 60 + waktu.minute
    if isinstance(waktu, (int, float)):
        return int(round(waktu * 60))
    if isinstance(waktu, str):
        bagian = waktu.strip().split(":")
        jam = int(bagian[0])
        menit = int(bagian[1]) if len(bagian) > 1 else 0
        return jam * 60 + menit
    raise ValueError("Format waktu tidak dikenali.")


def _format_jam(waktu: time | int | float | str) -> str:
    """Menyeragamkan tampilan jam menjadi string 'HH:MM'."""
    total_menit = _ke_menit(waktu)
    jam = total_menit // 60
    menit = total_menit % 60
    return f"{jam:02d}:{menit:02d}"


def _cari_fasilitas(daftar_fasilitas: list, id_fasilitas: str):
    """Mencari objek FasilitasKampus di dalam list berdasarkan id_fasilitas."""
    target = id_fasilitas.strip().upper()
    for fasilitas in daftar_fasilitas:
        if fasilitas.id_fasilitas.upper() == target:
            return fasilitas
    return None


def validasi_waktu(
    jam_mulai: time | int | float | str,
    jam_selesai: time | int | float | str,
) -> bool:
    """Memverifikasi jam_mulai < jam_selesai dan berada di jam operasional 07:00 - 21:00."""
    try:
        mulai_menit = _ke_menit(jam_mulai)
        selesai_menit = _ke_menit(jam_selesai)
    except (ValueError, IndexError):
        return False

    buka_operasional = 7 * 60
    tutup_operasional = 21 * 60

    if mulai_menit >= selesai_menit:
        return False
    if mulai_menit < buka_operasional or selesai_menit > tutup_operasional:
        return False
    return True


def cek_jadwal_bentrok(
    id_fasilitas: str,
    tanggal: str | date,
    jam_mulai: time | int | float | str,
    jam_selesai: time | int | float | str,
    daftar_reservasi: list[dict],
) -> bool:
    """Mengembalikan True jika ada reservasi Aktif yang tumpang tindih."""
    if not validasi_waktu(jam_mulai, jam_selesai):
        return True

    tgl_str = tanggal.isoformat() if isinstance(tanggal, date) else str(tanggal).strip()
    target_id = id_fasilitas.strip().upper()
    mulai_baru = _ke_menit(jam_mulai)
    selesai_baru = _ke_menit(jam_selesai)

    for rsv in daftar_reservasi:
        if (
            rsv.get("id_fasilitas", "").upper() == target_id
            and str(rsv.get("tanggal", "")).strip() == tgl_str
            and rsv.get("status_reservasi") == "Aktif"
        ):
            existing_mulai = _ke_menit(rsv["jam_mulai"])
            existing_selesai = _ke_menit(rsv["jam_selesai"])
            if mulai_baru < existing_selesai and selesai_baru > existing_mulai:
                return True

    return False


def buat_reservasi(
    nama_peminjam: str,
    id_fasilitas: str,
    tanggal: str | date,
    jam_mulai: time | int | float | str,
    jam_selesai: time | int | float | str,
    daftar_fasilitas: list,
    daftar_reservasi: list[dict],
) -> dict:
    """Membuat tiket reservasi baru jika input valid dan jadwal tidak bentrok."""
    if not nama_peminjam or not nama_peminjam.strip():
        raise ValueError("Nama peminjam tidak boleh kosong.")

    fasilitas = _cari_fasilitas(daftar_fasilitas, id_fasilitas)
    if fasilitas is None:
        raise ValueError(f"Fasilitas dengan ID '{id_fasilitas}' tidak ditemukan.")

    if not validasi_waktu(jam_mulai, jam_selesai):
        raise ValueError("Jam tidak valid. Pastikan jam selesai > jam mulai dan dalam jam 07:00 - 21:00.")

    if cek_jadwal_bentrok(fasilitas.id_fasilitas, tanggal, jam_mulai, jam_selesai, daftar_reservasi):
        raise ValueError("Jadwal bentrok dengan peminjaman lain pada fasilitas dan tanggal yang sama.")

    tgl_str = tanggal.isoformat() if isinstance(tanggal, date) else str(tanggal).strip()
    tiket_baru = {
        "id_reservasi": f"RSV-{len(daftar_reservasi) + 1:03d}",
        "nama_peminjam": nama_peminjam.strip(),
        "id_fasilitas": fasilitas.id_fasilitas,
        "tanggal": tgl_str,
        "jam_mulai": _format_jam(jam_mulai),
        "jam_selesai": _format_jam(jam_selesai),
        "status_reservasi": "Aktif",
    }

    daftar_reservasi.append(tiket_baru)
    fasilitas.ubah_status("Dipinjam")
    return tiket_baru


def kembalikan_pinjaman(
    id_reservasi: str,
    daftar_reservasi: list[dict],
    daftar_fasilitas: list,
) -> bool:
    """Mengubah status reservasi Aktif menjadi Selesai dan memulihkan status fasilitas."""
    target_rsv = id_reservasi.strip().upper()
    for rsv in daftar_reservasi:
        if rsv.get("id_reservasi", "").upper() == target_rsv:
            if rsv.get("status_reservasi") != "Aktif":
                return False

            rsv["status_reservasi"] = "Selesai"
            id_fas = rsv["id_fasilitas"]

            masih_aktif = any(
                item["id_fasilitas"] == id_fas and item["status_reservasi"] == "Aktif"
                for item in daftar_reservasi
            )
            fasilitas = _cari_fasilitas(daftar_fasilitas, id_fas)
            if fasilitas is not None and not masih_aktif:
                fasilitas.ubah_status("Tersedia")
            return True

    return False


def batalkan_reservasi(
    id_reservasi: str,
    daftar_reservasi: list[dict],
    daftar_fasilitas: list,
) -> bool:
    """Mengubah status reservasi Aktif menjadi Dibatalkan dan membebaskan slot jadwal."""
    target_rsv = id_reservasi.strip().upper()
    for rsv in daftar_reservasi:
        if rsv.get("id_reservasi", "").upper() == target_rsv:
            if rsv.get("status_reservasi") != "Aktif":
                return False

            rsv["status_reservasi"] = "Dibatalkan"
            id_fas = rsv["id_fasilitas"]

            masih_aktif = any(
                item["id_fasilitas"] == id_fas and item["status_reservasi"] == "Aktif"
                for item in daftar_reservasi
            )
            fasilitas = _cari_fasilitas(daftar_fasilitas, id_fas)
            if fasilitas is not None and not masih_aktif:
                fasilitas.ubah_status("Tersedia")
            return True

    return False


def hitung_statistik(
    daftar_fasilitas: list,
    daftar_reservasi: list[dict],
) -> dict:
    """Menghitung statistik fasilitas dan reservasi untuk dashboard."""
    total_aset = len(daftar_fasilitas)
    unit_tersedia = 0
    unit_terpinjam = 0

    for fasilitas in daftar_fasilitas:
        if fasilitas.status == "Tersedia":
            unit_tersedia += 1
        else:
            unit_terpinjam += 1

    total_reservasi = len(daftar_reservasi)
    reservasi_aktif = 0
    reservasi_selesai = 0
    reservasi_dibatalkan = 0
    frekuensi_fasilitas: dict[str, int] = {}

    for rsv in daftar_reservasi:
        status = rsv.get("status_reservasi")
        if status == "Aktif":
            reservasi_aktif += 1
        elif status == "Selesai":
            reservasi_selesai += 1
        elif status == "Dibatalkan":
            reservasi_dibatalkan += 1

        if status != "Dibatalkan":
            id_fas = rsv.get("id_fasilitas", "-")
            frekuensi_fasilitas[id_fas] = frekuensi_fasilitas.get(id_fas, 0) + 1

    fasilitas_terpopuler = "-"
    if frekuensi_fasilitas:
        fasilitas_terpopuler = max(frekuensi_fasilitas, key=frekuensi_fasilitas.get)

    persentase_ketersediaan = (
        round((unit_tersedia / total_aset) * 100, 1) if total_aset > 0 else 0.0
    )

    return {
        "total_aset": total_aset,
        "unit_tersedia": unit_tersedia,
        "unit_terpinjam": unit_terpinjam,
        "total_reservasi": total_reservasi,
        "reservasi_aktif": reservasi_aktif,
        "reservasi_selesai": reservasi_selesai,
        "reservasi_dibatalkan": reservasi_dibatalkan,
        "fasilitas_terpopuler": fasilitas_terpopuler,
        "persentase_ketersediaan": persentase_ketersediaan,
    }