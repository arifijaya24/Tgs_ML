"""Jalankan seluruh eksperimen: python run_all.py."""
from p14_common import run_stage

if __name__ == "__main__":
    for stage in range(1, 9):
        run_stage(stage)
