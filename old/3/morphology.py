from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = Path(__file__).resolve().parent
INPUT = BASE / "input.png"
THRESHOLD = 128  # Пиксели с яркостью от 128 считаем объектом
SE = np.ones((5, 5), dtype=bool)  # квадрат 5 на 5

# ВАРИАНТЫ SE
#  Размеры должны быть нечётными
# 1 означает «учитывать соседа», 0 — «пропустить эту клетку»

# Прямоугольник: 3 строки в высоту и 7 столбцов в ширину.
# SE = np.ones((3, 7), dtype=bool)

# Крест: центр и четыре ближайших соседа, без диагоналей.
# SE = np.array([[0, 1, 0],
#                [1, 1, 1],
#                [0, 1, 0]], dtype=bool)

# Круг
# radius = 3  # Радиус в пикселях; размер маски равен 2 * radius + 1.
# yy, xx = np.ogrid[-radius:radius + 1, -radius:radius + 1]
# SE = xx ** 2 + yy ** 2 <= radius ** 2

# Ромб: расстояние по строкам плюс расстояние по столбцам не больше радиуса.
# radius = 2
# yy, xx = np.ogrid[-radius:radius + 1, -radius:radius + 1]
# SE = np.abs(xx) + np.abs(yy) <= radius

# Горизонтальная линия длиной 7 пикселей.
# SE = np.ones((1, 7), dtype=bool)

# Вертикальная линия длиной 7 пикселей.
# SE = np.ones((7, 1), dtype=bool)

# Несимметричная маска: центр и сосед справа.
# При дилатации расширяет объект вправо; полезна для проверки отражения SE.
# SE = np.array([[0, 0, 0],
#                [0, 1, 1],
#                [0, 0, 0]], dtype=bool)


def validate_se(se):  # Проверяем маску перед применением алгоритмов.
    se = np.asarray(se)
    if se.ndim != 2 or se.size == 0:  # Нужна непустая двумерная матрица.
        raise ValueError("SE должен быть непустой двумерной матрицей")  # Объясняем неверный ввод.
    if any(size % 2 == 0 for size in se.shape):  # У нечётных размеров есть однозначный центральный пиксель.
        raise ValueError("Размеры SE должны быть нечётными")  # Чётные размеры в этой версии не поддерживаем.
    return se.astype(bool)  # Единицы становятся True, нули False.


def morphology_manual(image, se, operation):  # Общая ручная реализация двух операций.
    se = validate_se(se)  # Проверяем структурный элемент.
    image = np.asarray(image, dtype=bool)  # Работаем с бинарными значениями False и True.

    height, width = image.shape  # Получаем количество строк и столбцов.
    cy, cx = se.shape[0] // 2, se.shape[1] // 2  # Находим центр маски целочисленным делением.
    offsets = np.argwhere(se) - np.array([cy, cx])  # Получаем смещения только активных клеток маски.
    dilation = operation == "dilation"  # Запоминаем, выполняется ли наращивание.
    direction = -1 if dilation else 1  # Для дилатации отражаем смещения, для эрозии оставляем их.
    result = np.zeros_like(image)  # Создаём отдельное изображение результата, заполненное False.
    for y in range(height):  # Перебираем строки выходного изображения.
        for x in range(width):  # Перебираем столбцы выходного изображения.
            value = not dilation  # Для ИЛИ начинаем с False, для И — с True.
            for dy, dx in offsets:  # Обходим смещения, соответствующие единицам SE.
                ny, nx = y + direction * dy, x + direction * dx  # Вычисляем координаты проверяемого соседа.
                pixel = False  # За границами изображения всегда считаем фон.
                if 0 <= ny < height and 0 <= nx < width:  # Проверяем, попал ли сосед внутрь изображения.
                    pixel = bool(image[ny, nx])  # Читаем значение существующего соседа.
                if dilation and pixel:  # Для наращивания достаточно хотя бы одного белого соседа.
                    value = True  # Делаем выходной пиксель белым.
                    break  # Остальных соседей можно не проверять.
                if not dilation and not pixel:  # Для эрозии хотя бы один чёрный сосед нарушает условие.
                    value = False  # Делаем выходной пиксель чёрным.
                    break  # Остальные соседи уже не изменят результат.
            result[y, x] = value  # Записываем найденное значение в отдельный массив.
    return result  # Возвращаем готовое бинарное изображение.


def make_demo():  # Создаём пример
    image = np.zeros((128, 160), dtype=np.uint8)  # Создаём чёрное поле с яркостями от 0 до 255.
    image[20:90, 20:70] = 255  # Рисуем белый прямоугольник.
    image[45:60, 38:52] = 0  # Делаем в нём чёрное отверстие.
    yy, xx = np.indices(image.shape)  # Получаем координаты всех пикселей.
    image[(yy - 65) ** 2 + (xx - 115) ** 2 <= 25 ** 2] = 255  # Рисуем белый круг радиуса 25.
    image[105, 20:140] = 255  # Добавляем тонкую линию, которая исчезнет при эрозии.
    image[10, 100] = 255  # Добавляем одиночный белый пиксель.
    image[0:12, 140:160] = 255  # Добавляем объект на границе для проверки обработки края.
    Image.fromarray(image).save(INPUT)  # Сохраняем пример как обычный входной PNG.


def main():  # Объединяем загрузку, вычисления, сравнение и сохранение.
    se = validate_se(SE)  # Проверяем выбранный пользователем структурный элемент.
    if not INPUT.exists():  # Если входного файла пока нет, используем демонстрационный пример.
        make_demo()  # Создаём и сохраняем изображение с простыми фигурами.
    with Image.open(INPUT) as source:  # Открываем изображение и гарантируем закрытие файла.
        gray = np.array(source.convert("L"))  # Переводим изображение в оттенки серого.
    binary = gray >= THRESHOLD  # Превращаем яркости в бинарную маску объекта.
    own_d = morphology_manual(binary, se, "dilation")  # Вычисляем дилатацию вручную.
    own_e = morphology_manual(binary, se, "erosion")  # Вычисляем эрозию вручную.
    ref_d = ndimage.binary_dilation(binary, structure=se, iterations=1, border_value=0, origin=0)  # Считаем эталон дилатации с теми же параметрами.
    ref_e = ndimage.binary_erosion(binary, structure=se, iterations=1, border_value=0, origin=0)  # Считаем эталон эрозии с теми же параметрами.
    diff_d = ref_d.astype(np.int16) - own_d.astype(np.int16)  # Вычитаем свой результат из библиотечного без переполнения uint8.
    diff_e = ref_e.astype(np.int16) - own_e.astype(np.int16)  # Аналогично вычисляем знаковую разность для эрозии.
    for name, diff in (("dilation", diff_d), ("erosion", diff_e)):  # Обрабатываем обе карты различий.
        print(f"{name}: different pixels = {np.count_nonzero(diff)}")  # Печатаем число несовпадающих пикселей.
        print("First mismatches (row, col):", np.argwhere(diff != 0)[:10].tolist())  # Показываем координаты первых десяти ошибок, если они есть.
        np.save(BASE / f"{name}_difference.npy", diff)  # Сохраняем точные значения -1, 0, 1.
        Image.fromarray(((diff != 0) * 255).astype(np.uint8)).save(BASE / f"{name}_mismatch.png")  # Сохраняем белые отметки несовпадений на чёрном фоне.
    for name, data in (("binary", binary), ("dilation_manual", own_d), ("erosion_manual", own_e)):  # Перечисляем изображения для отдельных PNG.
        Image.fromarray((data * 255).astype(np.uint8)).save(BASE / f"{name}.png")  # Превращаем False/True в чёрный/белый и сохраняем.
    panels = [(binary, "Вход: бинарное"), (own_d, "Дилатация: вручную"), (ref_d, "Дилатация: SciPy"), (diff_d, "Разность: дилатация"), (se, "Структурный элемент"), (own_e, "Эрозия: вручную"), (ref_e, "Эрозия: SciPy"), (diff_e, "Разность: эрозия")]  # Задаём содержимое восьми панелей.
    fig, axes = plt.subplots(2, 4, figsize=(15, 7))  # Создаём сетку из двух строк и четырёх столбцов.
    for ax, (data, title) in zip(axes.flat, panels):  # Сопоставляем каждой панели её массив и заголовок.
        difference = title.startswith("Разность")  # Определяем, рисуем ли знаковую разность.
        ax.imshow(data, cmap="bwr" if difference else "gray", vmin=-1 if difference else 0, vmax=1, interpolation="nearest")
        ax.set_title(title)
        ax.axis("off")
        if title == "Структурный элемент":
            for (row, col), active in np.ndenumerate(se):
                ax.text(col, row, str(int(active)), ha="center", va="center", color="black" if active else "white", fontsize=8)
    fig.suptitle("Разность = SciPy − вручную: синий −1, белый 0, красный +1")
    fig.tight_layout()
    fig.savefig(BASE / "comparison.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    main()
