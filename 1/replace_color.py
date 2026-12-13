from collections import deque
from pathlib import Path
import colorsys
import numpy as np
from PIL import Image

def connected_region(mask, seed):
    height, width = mask.shape
    x0, y0 = seed
    selected = np.zeros_like(mask, dtype=bool)
    if not (0 <= x0 < width and 0 <= y0 < height) or not mask[y0, x0]:
        raise ValueError("Начальная точка должна принадлежать маске")
    selected[y0, x0] = True
    queue = deque([(x0, y0)])
    while queue:
        x, y = queue.popleft()
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < width and 0 <= ny < height:
                if mask[ny, nx] and (not selected[ny, nx]):
                    selected[ny, nx] = True
                    queue.append((nx, ny))
    return selected

def main():
    folder = Path(__file__).resolve().parent
    image = Image.open(folder / '1.jfif').convert('RGB')
    rgb = np.asarray(image)
    seed = (470, 500)
    r, g, b = rgb.astype(np.int16).transpose(2, 0, 1)
    yellow = (r >= 110) & (g >= 100) & (b <= 160) & (np.abs(r - g) <= 35) & (r >= 1.35 * b) & (g >= 1.35 * b)
    roi = rgb[480:521, 450:491]
    Image.fromarray(roi).save(folder / "results/roi.png")
    histogram = np.column_stack([np.bincount(roi[:, :, c].ravel(), minlength=256) for c in range(3)])
    np.savetxt(folder / "results/rgb_histogram.csv", histogram, delimiter=",", header="R,G,B", comments="", fmt="%d")
    print("RGB percentiles ROI (5, 50, 95):", np.percentile(roi.reshape(-1, 3), [5, 50, 95], axis=0))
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
    Image.fromarray(candidates.astype(np.uint8) * 255).save(folder / 'results/02_candidates.png')
    Image.fromarray(selected.astype(np.uint8) * 255).save(folder / 'results/03_selected.png')
    Image.fromarray(result).save(folder / 'results/04_result.png')
    assert np.array_equal(result[~selected], rgb[~selected])
    print('Выбрано пикселей:', int(selected.sum()))
    print('Результат сохранён:', folder / 'results/04_result.png')
if __name__ == '__main__':
    main()
