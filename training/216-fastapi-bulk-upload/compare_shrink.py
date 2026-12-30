"""사진 스무 장을 세 가지 방법으로 줄이며 시간을 재요. 먼저 uv run make_photos.py 20을 쳐요."""

import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

from PIL import Image, ImageOps


def shrink(path):
    with Image.open(path) as photo:
        small = ImageOps.exif_transpose(photo)
    small.thumbnail((1200, 1200))
    small.save(Path("samples") / f"small-{path.stem}.webp")


def measure(name, run):
    start = time.perf_counter()
    run()
    print(f"{name}  {time.perf_counter() - start:.1f}초")


def with_pool(pool, paths):
    with pool(4) as workers:
        list(workers.map(shrink, paths))


if __name__ == "__main__":
    paths = sorted(Path("samples").glob("product*.jpg"))
    measure("한 장씩 차례로 ", lambda: [shrink(path) for path in paths])
    measure("스레드 네 개   ", lambda: with_pool(ThreadPoolExecutor, paths))
    measure("프로세스 네 개 ", lambda: with_pool(ProcessPoolExecutor, paths))
    for path in Path("samples").glob("small-*.webp"):
        path.unlink()
