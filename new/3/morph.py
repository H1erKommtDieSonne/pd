# Задание 3. Дилатация (наращивание) и эрозия (сужение) своими руками
# + сравнение с готовыми функциями из scipy.
import os
import numpy as np
from PIL import Image
from scipy import ndimage
import matplotlib.pyplot as plt

# чтобы файлы искались в той же папке, где лежит скрипт
os.chdir(os.path.dirname(os.path.abspath(__file__)))


# ---------- Картинка ----------
# Открываем как серую (0..255) и делаем чёрно-белой: 1 = объект, 0 = фон
gray = np.array(Image.open("input.png").convert("L"))
img = np.zeros(gray.shape, dtype=int)
for y in range(gray.shape[0]):
    for x in range(gray.shape[1]):
        if gray[y, x] > 128:
            img[y, x] = 1


# ---------- Структурный элемент (SE) ----------
# Можно менять размер, ставить нули, делать любую форму.
# Размеры должны быть нечётными, чтобы был центр.
SE = np.array([
    [1, 1, 1, 1, 1],
    [1, 1, 1, 1, 1],
    [1, 1, 1, 1, 1],
    [1, 1, 1, 1, 1],
    [1, 1, 1, 1, 1],
])


def make_circle(r):
    # круглый SE радиуса r: единицы там, где точка внутри круга
    se = np.zeros((2 * r + 1, 2 * r + 1), dtype=int)
    for i in range(2 * r + 1):
        for j in range(2 * r + 1):
            if (i - r) ** 2 + (j - r) ** 2 <= r * r:
                se[i, j] = 1
    return se

# Например, чтобы взять круг, раскомментируй строку:
# SE = make_circle(3)


# ---------- Дилатация ----------
# Идея: в каждую белую точку картинки "ставим штамп" в форме SE.
# Всё, что накрыл штамп, становится белым. Объект растёт.
def dilation(img, se):
    h, w = img.shape
    sh, sw = se.shape
    cy = sh // 2   # центр SE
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
                            if 0 <= ny < h and 0 <= nx < w:   # не вылезаем за край
                                result[ny, nx] = 1
    return result


# ---------- Эрозия ----------
# Идея: прикладываем SE центром к точке. Точка остаётся белой,
# только если ВСЕ единицы SE попали на белые пиксели. Объект худеет.
# За краем картинки считаем, что фон (0).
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
                            ok = 0       # вылезли за край — там фон
                        elif img[ny, nx] == 0:
                            ok = 0       # попали на чёрный пиксель
            result[y, x] = ok
    return result


my_dil = dilation(img, SE)
my_ero = erosion(img, SE)

# То же самое стандартными функциями
lib_dil = ndimage.binary_dilation(img, structure=SE).astype(int)
lib_ero = ndimage.binary_erosion(img, structure=SE).astype(int)

# Вычитаем: 0 — совпало, 1 или -1 — отличается
diff_dil = lib_dil - my_dil
diff_ero = lib_ero - my_ero

print("SE:")
print(SE)
print("Дилатация: отличающихся пикселей =", np.count_nonzero(diff_dil))
print("Эрозия:    отличающихся пикселей =", np.count_nonzero(diff_ero))

# Если где-то отличается — печатаем координаты (строка, столбец)
if np.count_nonzero(diff_dil) > 0:
    print("Дилатация отличается в точках:", np.argwhere(diff_dil != 0)[:10])
if np.count_nonzero(diff_ero) > 0:
    print("Эрозия отличается в точках:", np.argwhere(diff_ero != 0)[:10])


# ---------- Рисуем ----------
pictures = [
    (img, "Исходная"), (my_dil, "Дилатация (моя)"), (lib_dil, "Дилатация (scipy)"), (abs(diff_dil), "Разница (белое = отличие)"),
    (SE, "SE"), (my_ero, "Эрозия (моя)"), (lib_ero, "Эрозия (scipy)"), (abs(diff_ero), "Разница (белое = отличие)"),
]
plt.figure(figsize=(14, 6))
for n in range(8):
    data, title = pictures[n]
    plt.subplot(2, 4, n + 1)
    plt.imshow(data, cmap="gray", vmin=0, vmax=1)   # чёрный = 0, белый = 1
    plt.title(title)
    if title != "SE":      # у SE оставляем рамку, иначе белый квадрат сольётся с фоном
        plt.axis("off")
plt.savefig("compare.png")
plt.show()
