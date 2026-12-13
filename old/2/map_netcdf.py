from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from netCDF4 import Dataset
import cartopy
import cartopy.crs as ccrs

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "igrf11.nc"
LON_BOUNDS = (40.0, 50.0)
LAT_BOUNDS = (35.0, 55.0)
TARGET_LEVEL = 0.0
cartopy.config["data_dir"] = HERE / "cartopy_data"

def nearest_slice(coordinates, bounds):
    first = int(np.argmin(np.abs(coordinates - bounds[0])))
    last = int(np.argmin(np.abs(coordinates - bounds[1])))
    start, stop = sorted((first, last))
    return slice(start, stop + 1)

with Dataset(SOURCE, "r") as ds:
    print("Format:", ds.data_model)
    for name, variable in ds.variables.items():  # Перебираем описания переменных без чтения поля
        attributes = {key: variable.getncattr(key) for key in variable.ncattrs()}  # Читаем атрибуты
        print(name, variable.dimensions, variable.shape, attributes)  # Печатаем структуру и метаданные
    lon = np.asarray(ds.variables["lon"][:])  # Читаем только небольшой вектор долгот
    lat = np.asarray(ds.variables["lat"][:])  # Читаем только небольшой вектор широт
    levels = np.asarray(ds.variables["level"][:])  # Читаем доступные вертикальные уровни
    field = ds.variables["data"]  # Ссылка на переменную в файле

    xs = nearest_slice(lon, LON_BOUNDS)  # Получаем срез по долготе
    ys = nearest_slice(lat, LAT_BOUNDS)  # Получаем срез по широте
    k = int(np.argmin(np.abs(levels - TARGET_LEVEL)))  # Находим индекс ближайшего уровня
    actual_level = float(levels[k])  # Запоминаем фактически выбранный уровень
    z = np.ma.masked_invalid(field[k, xs, ys]).T
    '''Выражение внутри квадратных скобок обращается непосредственно к переменной файла. 
    Вариант `field[:][k, xs, ys]` был бы неправильным для этого задания: сначала загрузился 
    бы весь куб. `masked_invalid` дополнительно скрывает NaN и бесконечности; 
    стандартные маски NetCDF сохраняются.'''
    x, y = lon[xs], lat[ys]  # Выделяем координаты выбранного окна
    total_count = int(np.prod(field.shape))  # Число значений полного куба без его чтения


print(f"Indices: level={k}, lon={xs}, lat={ys}")
print(f"Actual bounds: lon={x[0]}..{x[-1]}, lat={y[0]}..{y[-1]}")
print(f"Read {z.size} / {total_count} field values ({100*z.size/total_count:.4f}%)")
print(f"Window payload: {z.nbytes} bytes; range: {z.min():.3f}..{z.max():.3f}")

projection = ccrs.PlateCarree()  # Долгота и широта в градусах на прямоугольной карте
fig, ax = plt.subplots(figsize=(8, 10), subplot_kw={"projection": projection})  # Создаём карту
mesh = ax.pcolormesh(x, y, z, cmap="viridis", shading="nearest", transform=projection)  # Цвет ячейки = значение
if z.min() < z.max():  # Изолинии имеют смысл, если поле не постоянно
    heights = np.linspace(float(z.min()), float(z.max()), 9)[1:-1]  # Семь внутренних уровней значений
    lines = ax.contour(x, y, z, levels=heights, colors="white", linewidths=0.8, transform=projection)  # Изолинии
    ax.clabel(lines, inline=True, fontsize=8, fmt="%.0f", colors="#183042")  # Подписываем значения изолиний
ax.coastlines(resolution="110m", color="#152536", linewidth=1.0)  # Добавляем реальные контуры берегов
ax.set_extent([x.min(), x.max(), y.min(), y.max()], crs=projection)  # Показываем только выбранный участок
grid = ax.gridlines(draw_labels=True, linewidth=0.5, alpha=0.5, linestyle=":")  # Градусная сетка и подписи
grid.top_labels = False  # Убираем дублирующие подписи сверху
grid.right_labels = False  # Убираем дублирующие подписи справа
colorbar = fig.colorbar(mesh, ax=ax, shrink=0.8, pad=0.08)  # Цветовая шкала рядом с картой
colorbar.set_label("data (единицы в файле не указаны)")
ax.set_title(f"IGRF11 • цветовая карта и изолинии\nlevel = {actual_level:g}; окно {z.shape[1]} × {z.shape[0]} узлов", pad=18)  # Заголовок
fig.text(0.5, 0.035, "Белые линии соединяют точки с одинаковым значением data.\nПрочитан один уровень и только выбранное географическое окно.", ha="center", fontsize=10)  # Пояснение
fig.subplots_adjust(left=0.10, right=0.88, bottom=0.12, top=0.90)  # Место для подписей и пояснения
output = HERE / "map_igrf11.png"
fig.savefig(output, dpi=180, facecolor="white")
plt.close(fig)
print("Saved:", output)
