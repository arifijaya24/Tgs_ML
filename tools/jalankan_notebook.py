"""Eksekusi rentang notebook: python tools/jalankan_notebook.py --start 6 --end 7."""
from pathlib import Path
import json
import re
import time

import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parent.parent


class ProgressClient(NotebookClient):
    checkpoint_path = None
    show_progress = False

    def process_message(self, msg, cell, cell_index):
        if self.show_progress and msg.get("msg_type") == "stream":
            value = msg.get("content", {}).get("text", "")
            if any(word in value for word in ["Epoch ", "ms/step", "s/step", "Ekstraksi", "Waktu pelatihan", "Akurasi"]):
                print(re.sub(r"\x1b\[[0-9;]*m", "", value.strip()), flush=True)
        return super().process_message(msg, cell, cell_index)

    async def async_execute_cell(self, cell, cell_index, *args, **kwargs):
        result = await super().async_execute_cell(cell, cell_index, *args, **kwargs)
        if self.checkpoint_path is not None:
            nbformat.write(self.nb, self.checkpoint_path)
        return result


def main(start=1, end=5, kernel="python3", progress=False, checkpoint=False):
    if not 1 <= start <= end <= 14:
        raise ValueError("Rentang pertemuan harus 1 <= start <= end <= 14.")
    summary = []
    for number in range(start, end + 1):
        path = next((ROOT / f"pertemuan{number}").glob("*.ipynb"))
        print(f"Menjalankan P{number}: {path.name}", flush=True)
        notebook = nbformat.read(path, as_version=4)
        started = time.perf_counter()
        def report_cell(cell, cell_index, **kwargs):
            if cell.cell_type == "code":
                print(f"P{number}: menjalankan sel {cell_index + 1}/{len(notebook.cells)}", flush=True)
        try:
            client = ProgressClient(
                notebook, timeout=1800, kernel_name=kernel,
                resources={"metadata": {"path": str(path.parent)}},
                allow_errors=False,
                on_cell_start=report_cell,
            )
            client.show_progress = progress
            client.checkpoint_path = path if checkpoint else None
            client.execute()
        finally:
            # Simpan keluaran nyata, termasuk pesan error jika eksekusi gagal.
            notebook.metadata.kernelspec = {"display_name": "Python 3", "language": "python", "name": "python3"}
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
    target = ROOT / f"tools/hasil_eksekusi_p{start}_p{end}.json"
    target.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"Selesai. Output P{start}-P{end} tersimpan dalam file .ipynb.", flush=True)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start", type=int, default=1)
    parser.add_argument("--end", type=int, default=5)
    parser.add_argument("--kernel", default="python3", help="Nama kernel Jupyter yang digunakan.")
    parser.add_argument("--progress", action="store_true", help="Tampilkan progres epoch dari notebook.")
    parser.add_argument("--checkpoint", action="store_true", help="Simpan notebook setelah setiap sel selesai.")
    args = parser.parse_args()
    main(args.start, args.end, args.kernel, args.progress, args.checkpoint)
