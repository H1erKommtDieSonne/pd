from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
BASE = Path(__file__).resolve().parent
INPUT = BASE / 'input.png'
THRESHOLD = 128
SE = np.ones((5, 5), dtype=bool)

def validate_se(se):
    se = np.asarray(se)
    if se.ndim != 2 or se.size == 0:
        raise ValueError('SE должен быть непустой двумерной матрицей')
    if any((size % 2 == 0 for size in se.shape)):
        raise ValueError('Размеры SE должны быть нечётными')
    return se.astype(bool)

def morphology_manual(image, se, operation):
    if operation not in ("dilation", "erosion"):
        raise ValueError("Неизвестная операция")
    se = validate_se(se)
    image = np.asarray(image, dtype=bool)
    height, width = image.shape
    cy, cx = (se.shape[0] // 2, se.shape[1] // 2)
    offsets = np.argwhere(se) - np.array([cy, cx])
    dilation = operation == 'dilation'
    direction = -1 if dilation else 1
    result = np.zeros_like(image)
    for y in range(height):
        for x in range(width):
            value = not dilation
            for dy, dx in offsets:
                ny, nx = (y + direction * dy, x + direction * dx)
                pixel = False
                if 0 <= ny < height and 0 <= nx < width:
                    pixel = bool(image[ny, nx])
                if dilation and pixel:
                    value = True
                    break
                if not dilation and (not pixel):
                    value = False
                    break
            result[y, x] = value
    return result

def make_demo():
    image = np.zeros((128, 160), dtype=np.uint8)
    image[20:90, 20:70] = 255
    image[45:60, 38:52] = 0
    yy, xx = np.indices(image.shape)
    image[(yy - 65) ** 2 + (xx - 115) ** 2 <= 25 ** 2] = 255
    image[105, 20:140] = 255
    image[10, 100] = 255
    image[0:12, 140:160] = 255
    Image.fromarray(image).save(INPUT)

def main():
    se = validate_se(SE)
    if not INPUT.exists():
        make_demo()
    with Image.open(INPUT) as source:
        gray = np.array(source.convert('L'))
    binary = gray >= THRESHOLD
    own_d = morphology_manual(binary, se, 'dilation')
    own_e = morphology_manual(binary, se, 'erosion')
    ref_d = ndimage.binary_dilation(binary, structure=se, iterations=1, border_value=0, origin=0)
    ref_e = ndimage.binary_erosion(binary, structure=se, iterations=1, border_value=0, origin=0)
    diff_d = ref_d.astype(np.int16) - own_d.astype(np.int16)
    diff_e = ref_e.astype(np.int16) - own_e.astype(np.int16)
    for name, diff in (('dilation', diff_d), ('erosion', diff_e)):
        print(f'{name}: different pixels = {np.count_nonzero(diff)}')
        print('First mismatches (row, col):', np.argwhere(diff != 0)[:10].tolist())
        np.save(BASE / 'results' / f'{name}_difference.npy', diff)
        Image.fromarray(((diff != 0) * 255).astype(np.uint8)).save(BASE / 'results' / f'{name}_mismatch.png')
    for name, data in (('binary', binary), ('dilation_manual', own_d), ('erosion_manual', own_e)):
        Image.fromarray((data * 255).astype(np.uint8)).save(BASE / 'results' / f'{name}.png')
    panels = [(binary, 'Вход: бинарное'), (own_d, 'Дилатация: вручную'), (ref_d, 'Дилатация: SciPy'), (diff_d, 'Разность: дилатация'), (se, 'Структурный элемент'), (own_e, 'Эрозия: вручную'), (ref_e, 'Эрозия: SciPy'), (diff_e, 'Разность: эрозия')]
    fig, axes = plt.subplots(2, 4, figsize=(15, 7))
    for ax, (data, title) in zip(axes.flat, panels):
        difference = title.startswith('Разность')
        ax.imshow(data, cmap='bwr' if difference else 'gray', vmin=-1 if difference else 0, vmax=1, interpolation='nearest')
        ax.set_title(title)
        ax.axis('off')
        if title == 'Структурный элемент':
            for (row, col), active in np.ndenumerate(se):
                ax.text(col, row, str(int(active)), ha='center', va='center', color='black' if active else 'white', fontsize=8)
    fig.suptitle('Разность = SciPy − вручную: синий −1, белый 0, красный +1')
    fig.tight_layout()
    fig.savefig(BASE / 'results/comparison.png', dpi=150)
    plt.close(fig)
if __name__ == '__main__':
    main()
