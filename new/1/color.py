# Задание 1. Замена цвета: жёлтый лепесток перекрашиваем в красный.
import os
from PIL import Image
import matplotlib.pyplot as plt

# чтобы файлы искались в той же папке, где лежит скрипт
os.chdir(os.path.dirname(os.path.abspath(__file__)))

img = Image.open("1.jfif").convert("RGB")
pixels = img.load()          # pixels[x, y] -> (R, G, B)
width, height = img.size
print("Размер картинки:", width, "x", height)


# ---------- Шаг 1. Смотрим, какие цвета у жёлтого лепестка ----------
# Берём маленький квадрат прямо на жёлтом лепестке
x1, y1, x2, y2 = 450, 480, 490, 520

reds = []
greens = []
blues = []
for y in range(y1, y2):
    for x in range(x1, x2):
        r, g, b = pixels[x, y]
        reds.append(r)
        greens.append(g)
        blues.append(b)

print("В квадрате на лепестке:")
print("  R: от", min(reds), "до", max(reds), "среднее", sum(reds) // len(reds))
print("  G: от", min(greens), "до", max(greens), "среднее", sum(greens) // len(greens))
print("  B: от", min(blues), "до", max(blues), "среднее", sum(blues) // len(blues))

# Гистограмма: сколько пикселей имеют каждое значение канала
plt.hist(reds, bins=50, color="red", alpha=0.5, label="R")
plt.hist(greens, bins=50, color="green", alpha=0.5, label="G")
plt.hist(blues, bins=50, color="blue", alpha=0.5, label="B")
plt.xlabel("значение канала (0..255)")
plt.ylabel("количество пикселей")
plt.title("Цвета в квадрате на жёлтом лепестке")
plt.legend()
plt.savefig("histogram.png")
plt.close()


# ---------- Шаг 2. Пороги ----------
# Жёлтый = много красного + много зелёного + мало синего.
# Числа выбраны по гистограмме: R и G у лепестка высокие, B низкий.
# Пороги взяты с запасом, потому что у лепестка есть тени.
R_MIN = 150
G_MIN = 150
B_MAX = 100

# Ищем только в прямоугольнике вокруг жёлтого лепестка,
# иначе перекрасятся жёлтые блики капель на оранжевых лепестках.
AREA_X1, AREA_Y1, AREA_X2, AREA_Y2 = 420, 380, 540, 700


# ---------- Шаг 3. Маска и замена цвета ----------
mask = Image.new("L", (width, height), 0)   # чёрная картинка: белым отметим найденные пиксели
mask_pixels = mask.load()

result = img.copy()
result_pixels = result.load()

count = 0
for y in range(AREA_Y1, AREA_Y2):
    for x in range(AREA_X1, AREA_X2):
        r, g, b = pixels[x, y]
        if r >= R_MIN and g >= G_MIN and b <= B_MAX:
            mask_pixels[x, y] = 255
            # Жёлтый = красный + зелёный. Убираем зелёный (делаем его как синий) -> остаётся красный.
            # R не трогаем, поэтому тени и блики на лепестке сохраняются.
            result_pixels[x, y] = (r, b, b)
            count += 1

print("Перекрашено пикселей:", count)

mask.save("mask.png")
result.save("result.png")

# Показываем всё вместе
plt.figure(figsize=(15, 5))
plt.subplot(1, 3, 1)
plt.imshow(img)
plt.title("Исходная")
plt.subplot(1, 3, 2)
plt.imshow(mask, cmap="gray")
plt.title("Маска (что попало под пороги)")
plt.subplot(1, 3, 3)
plt.imshow(result)
plt.title("Результат")
plt.savefig("compare.png")
plt.show()
