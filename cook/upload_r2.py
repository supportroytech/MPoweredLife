"""Upload img/previous WebP files to the m-powered R2 bucket."""
from __future__ import annotations

import subprocess
import shutil
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUCKET = "m-powered"
WORKERS = 4


def upload(path: Path, npx: str):
    key = path.relative_to(ROOT).as_posix()
    command = [
        npx, "wrangler", "r2", "object", "put", f"{BUCKET}/{key}",
        "--file", str(path),
        "--content-type", "image/webp",
        "--cache-control", "public, max-age=2592000",
        "--remote",
    ]
    last = ""
    for _ in range(2):
        try:
            result = subprocess.run(
                command,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=120,
            )
        except subprocess.TimeoutExpired:
            last = "timeout"
            continue
        if result.returncode == 0:
            return key, None
        last = f"exit {result.returncode}"
    return key, last


def main():
    npx = shutil.which("npx")
    if not npx:
        raise SystemExit("npx was not found.")
    files = sorted((ROOT / "img" / "previous").rglob("*.webp"))
    print(f"uploading {len(files)}", flush=True)
    failed = []
    done = 0
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        futures = [pool.submit(upload, path, npx) for path in files]
        for future in as_completed(futures):
            key, error = future.result()
            done += 1
            if error:
                failed.append(key)
                print(f"FAIL {key}: {error}", flush=True)
            elif done % 25 == 0 or done == len(files):
                print(f"{done}/{len(files)}", flush=True)
    print(f"finished {done - len(failed)} ok, {len(failed)} failed", flush=True)
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
