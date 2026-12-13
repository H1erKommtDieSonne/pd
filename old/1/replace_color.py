
from collections import deque
from pathlib import Path
import colorsys

import numpy as np
from PIL import Image


def connected_region(mask, seed):

    height, width = mask.shape
    x0, y0 = seed

    selected = np.zeros_like(mask, dtype=bool)
    selected[y0, x0] = True
    queue = deque([(x0, y0)])
    while queue:
        x, y = queue.popleft()
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < width and 0 <= ny < height:
                if mask[ny, nx] and not selected[ny, nx]:
                    selected[ny, nx] = True
                    queue.append((nx, ny))
    return selected


def main():
    folder = Path(__file__).resolve().parent
    image = Image.open(folder / "1.jfif").convert("RGB")
    rgb = np.asarray(image)


    seed = (470, 500)

    r, g, b = rgb.astype(np.int16).transpose(2, 0, 1)
    yellow = ((r >= 110) & (g >= 100) & (b <= 160)
              & (np.abs(r - g) <= 35)
              & (r >= 1.35 * b) & (g >= 1.35 * b))


    candidates = yellow
    selected = connected_region(candidates, seed=seed)



    result = rgb.copy()
    source_hue = 60.0
    target_hue = 0.0

    ys, xs = np.nonzero(selected)
    for y, x in zip(ys, xs):
        red, green, blue = rgb[y, x] / 255.0
        hue, saturation, value = colorsys.rgb_to_hsv(red, green, blue)
        new_hue = (hue + (target_hue - source_hue) / 360.0) % 1.0
        new_rgb = colorsys.hsv_to_rgb(new_hue, saturation, value)
        result[y, x] = np.rint(np.array(new_rgb) * 255).astype(np.uint8)

    Image.fromarray(candidates.astype(np.uint8) * 255).save(folder / "02_candidates.png")
    Image.fromarray(selected.astype(np.uint8) * 255).save(folder / "03_selected.png")
    Image.fromarray(result).save(folder / "04_result.png")

    assert np.array_equal(result[~selected], rgb[~selected])
    print("Выбрано пикселей:", int(selected.sum()))
    print("Результат сохранён:", folder / "04_result.png")


if __name__ == "__main__":
    main()
