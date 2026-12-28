"""Check the published D12 measurement files without network or dependencies."""
from hashlib import sha256
import json
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
DIGESTS = {
    "counts.u8": "04b3b54c2b141b69b55709e1904045186e1af98237c95957871124e85cb60cf0",
    "observations.png": "da5016deda7288458acd409876eab890478f9e96bf0f1b1267f29dcae70a519e",
    "observed.json": "2dd0790a0d7f8e7a6357309059669905126eb4a779c545117806bd67ca744227",
}


def main():
    files = {k: (DATA / k).read_bytes() for k in DIGESTS}
    for path, digest in DIGESTS.items():
        if sha256(files[path]).hexdigest() != digest:
            raise SystemExit(f"{path}: checksum mismatch")
    counts = files["counts.u8"]
    meta = json.loads(files["observed.json"])
    if (meta["counts_shape"] != [500, 75] or meta["shots_per_cell"] != 10
            or len(counts) != 37500 or max(counts) > 10
            or len(meta["row_times_s"]) != 500 or len(meta["delay_ns"]) != 75
            or [sum(counts[c::75]) for c in range(75)] != meta["pooled_counts"]):
        raise SystemExit("Counts or metadata are inconsistent")
    prompt = (DATA.parent / "prompts/d13/full-compact-prompt.txt").read_text(encoding="utf-8")
    rows = prompt.split("row,time_s,counts_75\n", 1)[1].splitlines()
    if len(rows) != 500:
        raise SystemExit("Full-text packet row count mismatch")
    for i, row in enumerate(rows):
        idx, sec, symbols = row.split(",")
        if (int(idx) != i+1 or float(sec) != meta["row_times_s"][i]
                or bytes(ord(c)-97 for c in symbols) != counts[i*75:(i+1)*75]):
            raise SystemExit(f"Full-text packet mismatch at row {i+1}")
    print(f"Verified: 500 rows × 75 delays × 10 shots; {sum(counts):,} ones.")
    print("All 75 pooled totals match. No inference or hardware call.")


if __name__ == "__main__":
    main()
