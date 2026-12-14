"""Eksekusi dan simpan output notebook pertemuan 1-5 untuk tampilan GitHub."""
from pathlib import Path
import json
import time

import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parent.parent


def main():
    summary = []
    for number in range(1, 6):
        path = next((ROOT / f"pertemuan{number}").glob("*.ipynb"))
        print(f"Menjalankan P{number}: {path.name}", flush=True)
        notebook = nbformat.read(path, as_version=4)
        started = time.perf_counter()
        try:
            NotebookClient(
                notebook, timeout=1200, kernel_name="python3",
                resources={"metadata": {"path": str(path.parent)}},
                allow_errors=False,
            ).execute()
        finally:
            # Simpan keluaran nyata, termasuk pesan error jika eksekusi gagal.
            nbformat.write(notebook, path)
        nbformat.validate(notebook)
        code = [cell for cell in notebook.cells if cell.cell_type == "code" and cell.source.strip()]
        assert all(cell.execution_count is not None for cell in code), path.name
        errors = [out for cell in code for out in cell.outputs if out.output_type == "error"]
        assert not errors, (path.name, errors)
        outputs = sum(len(cell.outputs) for cell in code)
        figures = sum("image/png" in out.get("data", {}) for cell in code for out in cell.outputs)
        assert outputs > 0, path.name
        summary.append({"pertemuan": number, "notebook": str(path.relative_to(ROOT)),
                        "status": "OK", "code_cells": len(code), "outputs": outputs,
                        "embedded_png": figures, "seconds": round(time.perf_counter()-started, 2)})
        print(f"P{number} OK: {outputs} output, {figures} grafik tertanam.", flush=True)
    target = ROOT / "tools/hasil_eksekusi_p1_p5.json"
    target.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("Selesai. Output tersimpan dalam lima file .ipynb.", flush=True)


if __name__ == "__main__":
    main()
