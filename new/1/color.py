
import os
from PIL import Image
import matplotlib.pyplot as plt


os.chdir(os.path.dirname(os.path.abspath(__file__)))

img = Image.open("1.jfif").convert("RGB")
pixels = img.load()                  # pixels[x, y] в (R, G, B)
width, height = img.size
print("Размер", width, "x", height)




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

print("  R от", min(reds), "до", max(reds), "среднее", sum(reds) // len(reds))
print("  G от", min(greens), "до", max(greens), "среднее", sum(greens) // len(greens))
print("  B от", min(blues), "до", max(blues), "среднее", sum(blues) // len(blues))


plt.hist(reds, bins=50, color="red", alpha=0.5, label="R")
plt.hist(greens, bins=50, color="green", alpha=0.5, label="G")
plt.hist(blues, bins=50, color="blue", alpha=0.5, label="B")
plt.xlabel("значение канала")
plt.ylabel("кол во пикселей")
plt.title("")
plt.legend()
plt.savefig("histogram.png")
plt.close()



R_MIN = 150
G_MIN = 150
B_MAX = 100


AREA_X1, AREA_Y1, AREA_X2, AREA_Y2 = 420, 380, 540, 700
# AREA_X1, AREA_Y1, AREA_X2, AREA_Y2 = 0, 0, 1000, 1000


mask = Image.new("L", (width, height), 0)
mask_pixels = mask.load()

result = img.copy()
result_pixels = result.load()

count = 0
for y in range(AREA_Y1, AREA_Y2):
    for x in range(AREA_X1, AREA_X2):
        r, g, b = pixels[x, y]
        if r >= R_MIN and g >= G_MIN and b <= B_MAX:
            mask_pixels[x, y] = 255
            result_pixels[x, y] = (r, b, b)
            count += 1

print("Перекрашено", count)

mask.save("mask.png")
result.save("result.png")


plt.figure(figsize=(15, 5))
plt.subplot(1, 3, 1)
plt.imshow(img)
plt.title("")
plt.subplot(1, 3, 2)
plt.imshow(mask, cmap="gray")
plt.title("")
plt.subplot(1, 3, 3)
plt.imshow(result)
plt.title("")
plt.savefig("compare.png")
plt.show()
