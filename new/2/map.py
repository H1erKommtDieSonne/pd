# Задание 2. Карта по данным из NetCDF-файла (igrf11.nc).
# Главное: файл НЕ читаем целиком, берём только нужный кусочек.
import os
from netCDF4 import Dataset
import matplotlib.pyplot as plt
import cartopy
import cartopy.crs as ccrs

# чтобы файлы искались в той же папке, где лежит скрипт
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# Контуры материков лежат в папке cartopy_data (чтобы не скачивать из интернета)
cartopy.config["data_dir"] = "cartopy_data"

# Какой участок хотим (в градусах) и какой уровень
LON_MIN, LON_MAX = 40, 50     # долгота
LAT_MIN, LAT_MAX = 35, 55     # широта
LEVEL = 0                     # 0 = поверхность


# ---------- Шаг 1. Открываем файл и смотрим метаданные ----------
# Dataset только открывает файл: сами данные пока не читаются
ds = Dataset("igrf11.nc")

print(ds)  # общее описание файла: измерения и переменные
for name in ds.variables:
    var = ds.variables[name]
    print(name, "измерения:", var.dimensions, "размер:", var.shape)

# Координаты — это маленькие одномерные массивы, их можно прочитать целиком
lon = ds.variables["lon"][:]
lat = ds.variables["lat"][:]
level = ds.variables["level"][:]
print("долгота:", lon[0], "...", lon[-1])
print("широта:", lat[0], "...", lat[-1])
print("уровни:", level)


# ---------- Шаг 2. Ищем ближайшие индексы ----------
def nearest(array, value):
    # возвращает номер элемента массива, который ближе всего к value
    best = 0
    for i in range(len(array)):
        if abs(array[i] - value) < abs(array[best] - value):
            best = i
    return best


i1 = nearest(lon, LON_MIN)
i2 = nearest(lon, LON_MAX)
j1 = nearest(lat, LAT_MIN)
j2 = nearest(lat, LAT_MAX)
k = nearest(level, LEVEL)
print("индексы: lon", i1, "-", i2, " lat", j1, "-", j2, " level", k)


# ---------- Шаг 3. Читаем только нужный кусок ----------
# У переменной data порядок измерений (level, lon, lat).
# Срез [k, i1:i2+1, j1:j2+1] — из файла читается только это окошко.
data = ds.variables["data"][k, i1:i2 + 1, j1:j2 + 1]
total = ds.variables["data"].size   # сколько всего чисел в файле (это берётся из метаданных)
ds.close()

print("прочитано значений:", data.size, "из", total)
print("значения от", data.min(), "до", data.max())

x = lon[i1:i2 + 1]
y = lat[j1:j2 + 1]
z = data.T   # в файле (lon, lat), а для рисования нужно (lat, lon) -> транспонируем


# ---------- Шаг 4. Рисуем тепловую карту ----------
plt.figure(figsize=(7, 9))
ax = plt.axes(projection=ccrs.PlateCarree())   # обычная карта: x = долгота, y = широта

picture = ax.pcolormesh(x, y, z, cmap="viridis", shading="nearest")
ax.coastlines()                          # контуры материков
grid = ax.gridlines(draw_labels=True)    # сетка с подписями широт и долгот
grid.top_labels = False                  # подписи оставляем только снизу и слева
grid.right_labels = False
ax.set_extent([LON_MIN, LON_MAX, LAT_MIN, LAT_MAX])

plt.colorbar(picture, label="data")
plt.title("IGRF11, уровень " + str(level[k]))
plt.savefig("map.png", dpi=150)
plt.show()
