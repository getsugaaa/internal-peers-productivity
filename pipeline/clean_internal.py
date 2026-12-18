"""Langkah 1.1: bersihkan DATA PA -> data/interim/internal_clean.csv (lokal, tidak di-commit).

Jalankan:  python -m pipeline.clean_internal
"""
import datetime as dt
import json

import numpy as np
import pandas as pd

from pipeline import config as cfg


def parse_mixed_dates(series: pd.Series) -> pd.Series:
    """Excel menyimpan tanggal campur: sebagian datetime asli, sebagian teks m/d/yyyy.
    Datetime dipakai apa adanya; teks di-parse eksplisit dengan format m/d/yyyy."""
    is_dt = series.map(lambda v: isinstance(v, dt.datetime))
    parsed = pd.to_datetime(series.where(is_dt), errors="coerce")
    text = series.where(series.map(lambda v: isinstance(v, str)))
    parsed_text = pd.to_datetime(text, format="%m/%d/%Y", errors="coerce")
    return parsed.fillna(parsed_text)


def map_job_family(job: str) -> str:
    for keyword, family in cfg.JOB_FAMILY_RULES:
        if keyword in job:
            return family
    return cfg.UNMAPPED_LABEL


def map_job_rank(job: str) -> str:
    if "HEAD" in job:
        return "Head"
    if "OFFICER" in job:
        return "Officer"
    return cfg.UNMAPPED_LABEL


def add_pa_features(df: pd.DataFrame) -> pd.DataFrame:
    # PA di luar 1-6 (yaitu 0) dianggap kosong: tidak eligible
    df["pa_score"] = df["pa_raw"].where(df["pa_raw"].isin(cfg.PA_VALID))
    df["eligible"] = df["pa_score"].notna()
    band = pd.Series(np.nan, index=df.index, dtype="object")
    for name, (low, high) in cfg.PA_BANDS.items():
        band[df["pa_score"].between(low, high)] = name
    df["pa_band"] = band
    return df


def add_age_and_tenure(df: pd.DataFrame) -> pd.DataFrame:
    month = df["report_month"]
    age = (month - df["birth_date"]).dt.days / 365.25
    df["age_flag"] = age < cfg.MIN_ADULT_AGE  # lahir 2022 dll: tidak masuk akal
    df["age_years"] = age.where(~df["age_flag"])

    # Semua baris punya tanggal masuk, jadi masa kerja tidak dikosongkan.
    # Masa kerja negatif (masuk setelah bulan report) dibulatkan ke 0.
    # tenure_flag hanya penanda kualitas data: masuk SETELAH akhir bulan report.
    end_of_month = month + pd.offsets.MonthEnd(0)
    df["tenure_flag"] = df["join_date"] > end_of_month
    df["tenure_years"] = ((month - df["join_date"]).dt.days / 365.25).clip(lower=0)

    df["age_band"] = pd.cut(df["age_years"], cfg.AGE_BINS, labels=cfg.AGE_LABELS, right=False)
    df["tenure_band"] = pd.cut(df["tenure_years"], cfg.TENURE_BINS, labels=cfg.TENURE_LABELS, right=False)
    return df


def clean_internal() -> tuple[pd.DataFrame, dict]:
    raw = pd.read_excel(cfg.RAW_XLSX, sheet_name=cfg.RAW_SHEET)
    df = raw.rename(columns=cfg.COLUMN_RENAME)[list(cfg.COLUMN_RENAME.values())].copy()

    df["report_month"] = pd.to_datetime(df["report_month"])
    df["join_date"] = parse_mixed_dates(df["join_date_raw"])
    df["birth_date"] = parse_mixed_dates(df["birth_date_raw"])
    failed_join = int(df["join_date"].isna().sum())
    failed_birth = int(df["birth_date"].isna().sum())

    # Tgl Keluar: semua placeholder (00-00-0000 atau 00/00/0000) -> aktif
    exit_parsed = pd.to_datetime(df["exit_date_raw"], format="%d-%m-%Y", errors="coerce")
    exit_non_placeholder = int((~df["exit_date_raw"].str.startswith("00")).sum())

    df["area"] = df["area_raw"].str.replace("Wilayah Area ", "", regex=False).str.strip()
    df["function"] = df["directorate"].map(cfg.DIRECTORATE_TO_FUNCTION)
    df["level"] = df["rank_raw"].map(cfg.RANK_TO_LEVEL)
    df["contract"] = df["contract_raw"].map(cfg.CONTRACT_MAP)
    df["job_family"] = df["job"].map(map_job_family)
    df["job_rank"] = df["job"].map(map_job_rank)

    df = add_pa_features(df)
    df = add_age_and_tenure(df)

    keep = ["emp_id", "report_month", "area", "directorate", "function", "level", "contract",
            "gender", "education", "job", "job_family", "job_rank", "pa_raw", "pa_score", "eligible",
            "pa_band", "age_years", "age_band", "age_flag", "tenure_years", "tenure_band", "tenure_flag"]
    out = df[keep].copy()

    summary = {
        "rows": int(len(out)),
        "failed_parse_join_date": failed_join,
        "failed_parse_birth_date": failed_birth,
        "exit_date_non_placeholder": exit_non_placeholder,
        "tenure_flag_rows": int(out["tenure_flag"].sum()),
        "tenure_flag_pct": round(float(out["tenure_flag"].mean() * 100), 2),
        "join_after_report_date_rows": int((df["join_date"] > df["report_month"]).sum()),
        "age_flag_rows": int(out["age_flag"].sum()),
        "job_family_unmapped_rows": int((out["job_family"] == cfg.UNMAPPED_LABEL).sum()),
        "job_family_unmapped_pct": round(float((out["job_family"] == cfg.UNMAPPED_LABEL).mean() * 100), 2),
        "unmapped_jobs": sorted(out.loc[out["job_family"] == cfg.UNMAPPED_LABEL, "job"].unique().tolist()),
    }
    return out, summary


def main() -> None:
    cfg.INTERIM_DIR.mkdir(parents=True, exist_ok=True)
    out, summary = clean_internal()
    out.to_csv(cfg.CLEAN_CSV, index=False)
    cfg.CLEAN_SUMMARY.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Tersimpan: {cfg.CLEAN_CSV} ({len(out):,} baris)")
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
