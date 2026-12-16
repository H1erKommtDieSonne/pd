
import os
import numpy as np
from PIL import Image
from scipy import ndimage
import matplotlib.pyplot as plt


os.chdir(os.path.dirname(os.path.abspath(__file__)))




gray = np.array(Image.open("input.png").convert("L"))
img = np.zeros(gray.shape, dtype=int)
for y in range(gray.shape[0]):
    for x in range(gray.shape[1]):
        if gray[y, x] > 128:
            img[y, x] = 1







SE = np.array([
    [1, 1, 1, 1, 0],
    [1, 1, 1, 1, 0],
    [1, 1, 0, 1, 0],
    [1, 1, 1, 1, 0],
    [1, 1, 1, 1, 0],
])


def make_circle(r):
    se = np.zeros((2 * r + 1, 2 * r + 1), dtype=int)
    for i in range(2 * r + 1):
        for j in range(2 * r + 1):
            if (i - r) ** 2 + (j - r) ** 2 <= r * r:
                se[i, j] = 1
    return se


#SE = make_circle(3)



# Диллатация, в каждую белую точку картинки ставим штамп в форме SE
# Всё что накрыл штамп становится белым т е  Объект растёт
def dilation(img, se):
    h, w = img.shape
    sh, sw = se.shape
    cy = sh // 2
    cx = sw // 2
    result = np.zeros((h, w), dtype=int)
    for y in range(h):
        for x in range(w):
            if img[y, x] == 1:
                for i in range(sh):
                    for j in range(sw):
                        if se[i, j] == 1:
                            ny = y + (i - cy)
                            nx = x + (j - cx)
                            if 0 <= ny < h and 0 <= nx < w:
                                result[ny, nx] = 1
    return result



# Эрозия, прикладываем SE центром к точке. Точка остаётся белой,
# только если все единицы SE попали на белые пиксели. Объект уменьшается
# за краем картинки считаем что фон 0
def erosion(img, se):
    h, w = img.shape
    sh, sw = se.shape
    cy = sh // 2
    cx = sw // 2
    result = np.zeros((h, w), dtype=int)
    for y in range(h):
        for x in range(w):
            ok = 1
            for i in range(sh):
                for j in range(sw):
                    if se[i, j] == 1:
                        ny = y + (i - cy)
                        nx = x + (j - cx)
                        if ny < 0 or ny >= h or nx < 0 or nx >= w:
                            ok = 0              # вылезли за край и там фон
                        elif img[ny, nx] == 0:
                            ok = 0               # попали на чёрный пиксель
            result[y, x] = ok
    return result


my_dil = dilation(img, SE)
my_ero = erosion(img, SE)


lib_dil = ndimage.binary_dilation(img, structure=SE, border_value=1).astype(int)
lib_ero = ndimage.binary_erosion(img, structure=SE, border_value=1).astype(int)


diff_dil = lib_dil - my_dil
diff_ero = lib_ero - my_ero








pictures = [
    (img, "Исходная"), (my_dil, "Дилатация (моя)"), (lib_dil, "Дилатация (scipy)"), (abs(diff_dil), "Разница"),
    (SE, "SE"), (my_ero, "Эрозия (моя)"), (lib_ero, "Эрозия (scipy)"), (abs(diff_ero), "Разница"),
]
plt.figure(figsize=(14, 6))
for n in range(8):
    data, title = pictures[n]
    plt.subplot(2, 4, n + 1)
    plt.imshow(data, cmap="gray", vmin=0, vmax=1)
    plt.title(title)
    if title != "SE":
        plt.axis("off")
plt.savefig("compare.png")
plt.show()
