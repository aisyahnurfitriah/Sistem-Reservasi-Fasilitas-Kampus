from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

@dataclass
class Ruangan:
    kode: str
    nama: str
    gedung: str
    kapasitas: int
    fasilitas_tetap: list[str] = field(default_factory=list)
    status: str = "Tersedia"  # Tersedia / Pemeliharaan

@dataclass
class Proyektor:
    kode: str
    merk: str
    resolusi: str
    kondisi: str = "Baik"  # Baik / Perlu Servis / Rusak
    status: str = "Tersedia"  # Tersedia / Dipinjam / Pemeliharaan

@dataclass
class Reservasi:
    id_reservasi: str
    nama_peminjam: str
    nim_nip: str
    keperluan: str
    tanggal: str  # Format: YYYY-MM-DD
    jam_mulai: str  # Format: HH:MM
    jam_selesai: str  # Format: HH:MM
    kode_ruangan: Optional[str] = None
    kode_proyektor: Optional[str] = None
    status: str = "Disetujui"  # Menunggu / Disetujui / Ditolak / Selesai / Dibatalkan
    dibuat_pada: str = field(
        default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )