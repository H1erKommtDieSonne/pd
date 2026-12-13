# Построчный разбор map_netcdf.py

Номера соответствуют строкам исходного файла. Пустые строки лишь разделяют смысловые блоки.

### Строка 1

```python
from pathlib import Path
```

Работа с путями независимо от текущей папки.

### Строка 2

```python
import matplotlib
```

Основной пакет построения графиков.

### Строка 3

```python
matplotlib.use("Agg")
```

Сохранение рисунка без открытия графического окна.

### Строка 4

```python
import matplotlib.pyplot as plt
```

Функции для рисунка и цветовой шкалы.

### Строка 5

```python
import numpy as np
```

Массивы и поиск ближайших координат.

### Строка 6

```python
from netCDF4 import Dataset
```

Доступ к NetCDF и чтение срезов с диска.

### Строка 7

```python
import cartopy
```

Настройки картографической библиотеки.

### Строка 8

```python
import cartopy.crs as ccrs
```

Географические проекции.

### Строка 10

```python
HERE = Path(__file__).resolve().parent
```

Папка, в которой находится скрипт.

### Строка 11

```python
SOURCE = HERE.parent / "igrf11.nc"
```

Входной файл лежит на уровень выше.

### Строка 12

```python
LON_BOUNDS = (40.0, 50.0)
```

Запрошенный диапазон восточной долготы.

### Строка 13

```python
LAT_BOUNDS = (35.0, 55.0)
```

Запрошенный диапазон северной широты.

### Строка 14

```python
TARGET_LEVEL = 0.0
```

Требуемое значение вертикальной координаты.

### Строка 15

```python
cartopy.config["data_dir"] = HERE / "cartopy_data"
```

Локальный кеш контуров берегов.

### Строка 17

```python
def nearest_slice(coordinates, bounds):
```

Перевод географических границ в срез индексов.

### Строка 18

```python
    first = int(np.argmin(np.abs(coordinates - bounds[0])))
```

Ближайший узел к первой границе.

### Строка 19

```python
    last = int(np.argmin(np.abs(coordinates - bounds[1])))
```

Ближайший узел ко второй границе.

### Строка 20

```python
    start, stop = sorted((first, last))
```

Правильный порядок даже для убывающей оси.

### Строка 21

```python
    return slice(start, stop + 1)
```

Правая граница Python исключается, поэтому добавляем 1.

### Строка 23

```python
with Dataset(SOURCE, "r") as ds:
```

Открываем файл только для чтения; блок сам закроет его.

### Строка 24

```python
    print("Format:", ds.data_model)
```

Показываем формат контейнера.

### Строка 25

```python
    for name, variable in ds.variables.items():
```

Перебираем описания переменных без чтения поля.

### Строка 26

```python
        attributes = {key: variable.getncattr(key) for key in variable.ncattrs()}
```

Читаем атрибуты.

### Строка 27

```python
        print(name, variable.dimensions, variable.shape, attributes)
```

Печатаем структуру и метаданные.

### Строка 28

```python
    lon = np.asarray(ds.variables["lon"][:])
```

Читаем только небольшой вектор долгот.

### Строка 29

```python
    lat = np.asarray(ds.variables["lat"][:])
```

Читаем только небольшой вектор широт.

### Строка 30

```python
    levels = np.asarray(ds.variables["level"][:])
```

Читаем доступные вертикальные уровни.

### Строка 31

```python
    field = ds.variables["data"]
```

Ссылка на переменную в файле, а не загруженный куб.

### Строка 32

```python
    if field.dimensions != ("level", "lon", "lat"):
```

Проверяем ожидаемый порядок измерений.

### Строка 33

```python
        raise ValueError("Expected data(level, lon, lat)")
```

Останавливаемся при другой структуре.

### Строка 34

```python
    if not (lon.min() <= LON_BOUNDS[0] < LON_BOUNDS[1] <= lon.max()):
```

Проверяем долготы.

### Строка 35

```python
        raise ValueError("Longitude bounds must lie inside the coordinate range")
```

Сообщаем ошибку.

### Строка 36

```python
    if not (lat.min() <= LAT_BOUNDS[0] < LAT_BOUNDS[1] <= lat.max()):
```

Проверяем широты.

### Строка 37

```python
        raise ValueError("Latitude bounds must lie inside the coordinate range")
```

Сообщаем ошибку.

### Строка 38

```python
    xs = nearest_slice(lon, LON_BOUNDS)
```

Получаем срез по долготе.

### Строка 39

```python
    ys = nearest_slice(lat, LAT_BOUNDS)
```

Получаем срез по широте.

### Строка 40

```python
    k = int(np.argmin(np.abs(levels - TARGET_LEVEL)))
```

Находим индекс ближайшего уровня.

### Строка 41

```python
    actual_level = float(levels[k])
```

Запоминаем фактически выбранный уровень.

### Строка 42

```python
    if actual_level != TARGET_LEVEL:
```

Не подменяем поверхность другим уровнем молча.

### Строка 43

```python
        raise ValueError(f"Requested level is absent; nearest is {actual_level}")
```

Объясняем причину.

### Строка 44

```python
    z = np.ma.masked_invalid(field[k, xs, ys]).T
```

ЧИТАЕМ ТОЛЬКО ОКНО; меняем порядок на lat, lon.

### Строка 45

```python
    x, y = lon[xs], lat[ys]
```

Выделяем координаты выбранного окна.

### Строка 46

```python
    total_count = int(np.prod(field.shape))
```

Число значений полного куба без его чтения.

### Строка 48

```python
if z.count() == 0:
```

Проверяем, что в окне есть хотя бы одно допустимое значение.

### Строка 49

```python
    raise ValueError("The selected window contains no valid data")
```

Не строим пустую карту.

### Строка 50

```python
print(f"Indices: level={k}, lon={xs}, lat={ys}")
```

Индексы можно показать при защите работы.

### Строка 51

```python
print(f"Actual bounds: lon={x[0]}..{x[-1]}, lat={y[0]}..{y[-1]}")
```

Фактические границы узлов.

### Строка 52

```python
print(f"Read {z.size} / {total_count} field values ({100*z.size/total_count:.4f}%)")
```

Доля поля.

### Строка 53

```python
print(f"Window payload: {z.nbytes} bytes; range: {z.min():.3f}..{z.max():.3f}")
```

Размер массива и диапазон.

### Строка 55

```python
projection = ccrs.PlateCarree()
```

Долгота и широта в градусах на прямоугольной карте.

### Строка 56

```python
fig, ax = plt.subplots(figsize=(8, 10), subplot_kw={"projection": projection})
```

Создаём карту.

### Строка 57

```python
mesh = ax.pcolormesh(x, y, z, cmap="viridis", shading="nearest", transform=projection)
```

Цвет ячейки = значение.

### Строка 58

```python
if z.min() < z.max():
```

Изолинии имеют смысл, если поле не постоянно.

### Строка 59

```python
    heights = np.linspace(float(z.min()), float(z.max()), 9)[1:-1]
```

Семь внутренних уровней значений.

### Строка 60

```python
    lines = ax.contour(x, y, z, levels=heights, colors="white", linewidths=0.8, transform=projection)
```

Изолинии.

### Строка 61

```python
    ax.clabel(lines, inline=True, fontsize=8, fmt="%.0f", colors="#183042")
```

Подписываем значения изолиний.

### Строка 62

```python
ax.coastlines(resolution="110m", color="#152536", linewidth=1.0)
```

Добавляем реальные контуры берегов.

### Строка 63

```python
ax.set_extent([x.min(), x.max(), y.min(), y.max()], crs=projection)
```

Показываем только выбранный участок.

### Строка 64

```python
grid = ax.gridlines(draw_labels=True, linewidth=0.5, alpha=0.5, linestyle=":")
```

Градусная сетка и подписи.

### Строка 65

```python
grid.top_labels = False
```

Убираем дублирующие подписи сверху.

### Строка 66

```python
grid.right_labels = False
```

Убираем дублирующие подписи справа.

### Строка 67

```python
colorbar = fig.colorbar(mesh, ax=ax, shrink=0.8, pad=0.08)
```

Цветовая шкала рядом с картой.

### Строка 68

```python
colorbar.set_label("data (единицы в файле не указаны)")
```

Не выдумываем единицы измерения.

### Строка 69

```python
ax.set_title(f"IGRF11 • цветовая карта и изолинии\nlevel = {actual_level:g}; окно {z.shape[1]} × {z.shape[0]} узлов", pad=18)
```

Заголовок.

### Строка 70

```python
fig.text(0.5, 0.035, "Белые линии соединяют точки с одинаковым значением data.\nПрочитан один уровень и только выбранное географическое окно.", ha="center", fontsize=10)
```

Пояснение метода.

### Строка 71

```python
fig.subplots_adjust(left=0.10, right=0.88, bottom=0.12, top=0.90)
```

Место для подписей и пояснения.

### Строка 72

```python
output = HERE / "map_igrf11.png"
```

Имя выходного рисунка.

### Строка 73

```python
fig.savefig(output, dpi=180, facecolor="white")
```

Сохраняем карту в PNG.

### Строка 74

```python
plt.close(fig)
```

Освобождаем память, занятую рисунком.

### Строка 75

```python
print("Saved:", output)
```

Сообщаем путь к готовой карте.
