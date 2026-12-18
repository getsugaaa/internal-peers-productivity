"""Langkah 1.2: cek validasi data bersih. Semua harus lolos sebelum lanjut.

Jalankan:  python -m pipeline.validate_internal
"""
import json
import sys

import pandas as pd

from pipeline import config as cfg


def run_checks(df: pd.DataFrame, summary: dict) -> list[tuple[str, bool, str]]:
    results = []

    def check(name: str, ok: bool, detail: str) -> None:
        results.append((name, bool(ok), detail))

    month_key = df["report_month"].dt.strftime("%Y-%m")
    check("1a. Jumlah baris", len(df) == cfg.EXPECTED_ROWS, f"{len(df):,} (harap {cfg.EXPECTED_ROWS:,})")
    dup = int(df.duplicated(["emp_id", "report_month"]).sum())
    check("1b. (NIP, bulan) unik", dup == 0, f"duplikat = {dup}")

    headcount = month_key.value_counts().sort_index().to_dict()
    check("2. Headcount per bulan", headcount == cfg.EXPECTED_HEADCOUNT,
          ", ".join(f"{k[5:]}:{v:,}" for k, v in headcount.items()))

    valid_pa = df["pa_score"].dropna().isin(list(cfg.PA_VALID)).all()
    eligible = int(df["eligible"].sum())
    expected_eligible = cfg.EXPECTED_ROWS - cfg.EXPECTED_PA_ZERO
    check("3a. pa_score hanya kosong atau 1-6", valid_pa, f"min={df['pa_score'].min()}, max={df['pa_score'].max()}")
    check("3b. Eligible total", eligible == expected_eligible, f"{eligible:,} (harap {expected_eligible:,})")

    for col in ["function", "level", "contract", "area", "job_family"]:
        n_missing = int(df[col].isna().sum())
        check(f"4. {col} tanpa NaN", n_missing == 0, f"kosong = {n_missing}")

    check("7a. Tanggal gagal parse (masuk, lahir)",
          summary["failed_parse_join_date"] == 0 and summary["failed_parse_birth_date"] == 0,
          f"masuk={summary['failed_parse_join_date']}, lahir={summary['failed_parse_birth_date']}")
    check("7b. Tgl Keluar semua placeholder (aktif)", summary["exit_date_non_placeholder"] == 0,
          f"bukan placeholder = {summary['exit_date_non_placeholder']}")
    check("7c. Flag usia < 18 dilaporkan", True, f"{summary['age_flag_rows']} baris")
    check("7d. Flag masuk setelah akhir bulan report dilaporkan", int(df["tenure_years"].isna().sum()) == 0,
          f"{summary['tenure_flag_rows']:,} baris ({summary['tenure_flag_pct']}%); masa kerja tetap dihitung (dibulatkan ke 0), "
          f"tenure kosong = {int(df['tenure_years'].isna().sum())}")
    check("7e. Job family tidak terpetakan dilaporkan", True,
          f"{summary['job_family_unmapped_rows']:,} baris ({summary['job_family_unmapped_pct']}%)")
    return results


def main() -> None:
    df = pd.read_csv(cfg.CLEAN_CSV, parse_dates=["report_month"])
    summary = json.loads(cfg.CLEAN_SUMMARY.read_text(encoding="utf-8"))
    results = run_checks(df, summary)
    for name, ok, detail in results:
        print(f"[{'LOLOS' if ok else 'GAGAL'}] {name}: {detail}")
    failed = [r for r in results if not r[1]]
    print(f"\nRingkasan: {len(results) - len(failed)}/{len(results)} cek lolos")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
