
import os
from netCDF4 import Dataset
import matplotlib.pyplot as plt
import cartopy
import cartopy.crs as ccrs


os.chdir(os.path.dirname(os.path.abspath(__file__)))


cartopy.config["data_dir"] = "cartopy_data"


LON_MIN, LON_MAX = 40, 50
LAT_MIN, LAT_MAX = 35, 55
LEVEL = 0
AFRICA_EXTENT = (-26, 58, -36, 39)



ds = Dataset("igrf11.nc")

print(ds)
for name in ds.variables:
    var = ds.variables[name]
    print(name, "измерения", var.dimensions, "размер", var.shape)


lon = ds.variables["lon"][:]
lat = ds.variables["lat"][:]
level = ds.variables["level"][:]
print("долгота", lon[0], "   ", lon[-1])
print("широта", lat[0], "   ", lat[-1])
print("уровни", level)



def nearest(array, value):
    best = 0
    for i in range(len(array)):
        if abs(array[i] - value) < abs(array[best] - value):
            best = i
    return best


def draw_map(x, y, values, title, filename, figsize, extent=None, coastline_scale="110m"):
    projection = ccrs.PlateCarree()
    plt.figure(figsize=figsize)
    ax = plt.axes(projection=projection)

    # После транспонирования строки соответствуют широтам, столбцы — долготам.
    # Cartopy переносит долготы из диапазона 0–360° на карту с центром в 0°.
    picture = ax.pcolormesh(
        x, y, values.T, cmap="viridis", shading="nearest", transform=projection
    )
    ax.coastlines(resolution=coastline_scale)
    grid = ax.gridlines(draw_labels=True)
    grid.top_labels = False
    grid.right_labels = False
    if extent is None:
        ax.set_global()
    else:
        ax.set_extent(extent, crs=projection)

    plt.colorbar(picture, label="data")
    plt.title(title)
    plt.savefig(filename, dpi=150)


i1 = nearest(lon, LON_MIN)
i2 = nearest(lon, LON_MAX)
j1 = nearest(lat, LAT_MIN)
j2 = nearest(lat, LAT_MAX)
k = nearest(level, LEVEL)
print("индексы lon", i1, "-", i2, " lat", j1, "-", j2, " level", k)



# У переменной data порядок измерений (level, lon, lat)
# Срез [k, i1:i2+1, j1:j2+1]
data = ds.variables["data"][k, i1:i2 + 1, j1:j2 + 1]
total = ds.variables["data"].size
world_data = ds.variables["data"][k, :, :]
ds.close()

print("прочитано значений", data.size, "из", total)
print("значения от", data.min(), "до", data.max())

x = lon[i1:i2 + 1]
y = lat[j1:j2 + 1]
title = f"IGRF11, уровень {level[k]}"

draw_map(
    x, y, data, title, "map.png", (7, 9),
    extent=(LON_MIN, LON_MAX, LAT_MIN, LAT_MAX), coastline_scale="10m"
)
draw_map(lon, lat, world_data, f"{title} — мир", "map_world.png", (12, 6))
draw_map(
    lon, lat, world_data, f"{title} — Африка", "map_africa.png", (8, 8),
    extent=AFRICA_EXTENT
)
plt.show()
