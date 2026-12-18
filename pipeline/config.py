"""Semua aturan bisnis dan path di satu tempat.
Ubah aturan (band, mapping) di sini, bukan di skrip lain."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW_XLSX = ROOT / "data" / "raw" / "Use_Case_HC_-_MT_BA_-_Internal_Productivity.xlsx"
RAW_SHEET = "DATA PA"
INTERIM_DIR = ROOT / "data" / "interim"
CLEAN_CSV = INTERIM_DIR / "internal_clean.csv"
CLEAN_SUMMARY = INTERIM_DIR / "clean_summary.json"
PROCESSED_DIR = ROOT / "data" / "processed"

# Nama kolom asli di Excel -> nama kolom kerja (Inggris, singkat)
COLUMN_RENAME = {
    "NIP Dummy": "emp_id",
    "AREA (Personel)": "area_raw",
    "DIREKTORAT (Layer 2)": "directorate",
    "LOKASI KERJA": "work_location",
    "JOB": "job",
    "Tgl. Masuk": "join_date_raw",
    "Tgl Keluar": "exit_date_raw",
    "Tgl Lahir": "birth_date_raw",
    "Work Contr": "contract_raw",
    "JNS KEL": "gender",
    "PANGKAT": "rank_raw",
    "LAST EDU": "education",
    "PA (bulan report)": "pa_raw",
    "Bulan Report": "report_month",
}
# Name Dummy sengaja tidak dibawa (kosong seluruh Februari, tidak dipakai).

# Fungsi dari direktorat (brief: SSD = SALES; Collection & Legal dan AR Management = COLLECTION)
DIRECTORATE_TO_FUNCTION = {
    "SALES,SERVICE & DISTRIBUTION DIRECTORATE": "SALES",
    "COLLECTION & LEGAL DIRECTORATE": "COLLECTION",
    "AR MANAGEMENT & LEGAL DIRECTORATE": "COLLECTION",
}

# Pangkat -> level (brief: SH = Supervisor, STAFF = Staff). ASM tidak ada di brief [ASUMSI]
RANK_TO_LEVEL = {"SH": "Supervisor", "STAFF": "Staff", "ASM": "Lainnya (ASM)"}

# Kontrak: Honorer dan Probation sangat kecil, digabung [ASUMSI]
CONTRACT_MAP = {
    "Permanent": "Permanent",
    "Contract": "Contract",
    "Outsources": "Outsources",
    "Honorer": "Lainnya",
    "Probation": "Lainnya",
}

# PA valid hanya 1-6. Nilai 0 dianggap belum/tidak eligible [ASUMSI]
PA_VALID = range(1, 7)
PA_BANDS = {"Rendah": (1, 2), "Sedang": (3, 4), "Tinggi": (5, 6)}  # [ASUMSI]

# Band usia dan masa kerja (tahun) [ASUMSI]
AGE_BINS = [0, 25, 30, 35, 40, 45, 200]
AGE_LABELS = ["<25", "25-29", "30-34", "35-39", "40-44", "45+"]
TENURE_BINS = [0, 1, 3, 5, 10, 200]
TENURE_LABELS = ["<1", "1-<3", "3-<5", "5-<10", "10+"]
MIN_ADULT_AGE = 18

# Job family: urutan penting, kata kunci pertama yang cocok dipakai.
# Singkatan tak jelas (CMH, CRH, CRO, CREDIT FIELD, COMMERCIAL ACCOUNT) sengaja
# dibiarkan "Lainnya" supaya tidak menebak [TIDAK TAHU artinya].
JOB_FAMILY_RULES = [
    ("REMEDIAL", "Remedial"),
    ("PROBLEM ACCOUNT", "Problem Account"),
    ("A/R", "A/R"),
    ("CREDIT MARKETING", "Credit Marketing"),
    ("CREDIT CHANNELING", "Credit Channeling"),
    ("CREDIT RETENTION", "Credit Retention"),
    ("SALES", "Sales"),
    ("RELATIONSHIP", "Relationship"),
]
UNMAPPED_LABEL = "Lainnya"

# Angka acuan dari data mentah (dipakai validasi)
EXPECTED_ROWS = 148466
EXPECTED_HEADCOUNT = {
    "2026-01": 15458, "2026-02": 15472, "2026-03": 15389,
    "2026-04": 16111, "2026-05": 16049, "2026-06": 16517,
    "2026-07": 17194, "2026-08": 17910, "2026-09": 18366,
}
EXPECTED_PA_ZERO = 860
