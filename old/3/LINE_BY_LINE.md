# Построчный разбор morphology.py

Номера относятся к исходной версии morphology.py до добавления закомментированных вариантов SE; соответствующие строки находите по тексту кода. Пустые строки только разделяют смысловые блоки.

### Строка 1

```python
from pathlib import Path
```

Работаем с путями к файлам независимо от текущей папки.

### Строка 2

```python
import numpy as np
```

Используем массивы для хранения изображения и маски.

### Строка 3

```python
from PIL import Image
```

Читаем и сохраняем изображения.

### Строка 4

```python
from scipy import ndimage
```

Используем готовые операции только для проверки.

### Строка 5

```python
import matplotlib
```

Подключаем библиотеку построения рисунков.

### Строка 6

```python
matplotlib.use("Agg")
```

Сохраняем рисунок без открытия графического окна.

### Строка 7

```python
import matplotlib.pyplot as plt
```

Получаем функции для создания рисунка.

### Строка 9

```python
BASE = Path(__file__).resolve().parent
```

Находим папку самого скрипта.

### Строка 10

```python
INPUT = BASE / "input.png"
```

Здесь можно указать путь к своему изображению.

### Строка 11

```python
THRESHOLD = 128
```

Пиксели с яркостью от 128 считаем объектом.

### Строка 12

```python
SE = np.ones((5, 5), dtype=bool)
```

Структурный элемент: квадрат 5 на 5.

### Строка 15

```python
def validate_se(se):
```

Проверяем маску перед применением алгоритмов.

### Строка 16

```python
    se = np.asarray(se)
```

Превращаем список или массив в массив NumPy.

### Строка 17

```python
    if se.ndim != 2 or se.size == 0:
```

Нужна непустая двумерная матрица.

### Строка 18

```python
        raise ValueError("SE должен быть непустой двумерной матрицей")
```

Объясняем неверный ввод.

### Строка 19

```python
    if any(size % 2 == 0 for size in se.shape):
```

У нечётных размеров есть однозначный центральный пиксель.

### Строка 20

```python
        raise ValueError("Размеры SE должны быть нечётными")
```

Чётные размеры в этой версии не поддерживаем.

### Строка 21

```python
    if not np.all((se == 0) | (se == 1)) or not np.any(se):
```

Разрешаем только 0 и 1 и хотя бы одну единицу.

### Строка 22

```python
        raise ValueError("SE должен содержать только 0 и 1 и хотя бы одну единицу")
```

Сообщаем об ошибке маски.

### Строка 23

```python
    return se.astype(bool)
```

Единицы становятся True, нули — False.

### Строка 26

```python
def morphology_manual(image, se, operation):
```

Общая ручная реализация двух операций.

### Строка 27

```python
    se = validate_se(se)
```

Проверяем структурный элемент.

### Строка 28

```python
    image = np.asarray(image, dtype=bool)
```

Работаем с бинарными значениями False и True.

### Строка 29

```python
    if image.ndim != 2 or image.size == 0:
```

Проверяем размерность и непустоту изображения.

### Строка 30

```python
        raise ValueError("Нужно непустое двумерное изображение")
```

Отклоняем неподходящие данные.

### Строка 31

```python
    if operation not in ("dilation", "erosion"):
```

Проверяем название операции.

### Строка 32

```python
        raise ValueError("Операция: dilation или erosion")
```

Сообщаем допустимые варианты.

### Строка 33

```python
    height, width = image.shape
```

Получаем количество строк и столбцов.

### Строка 34

```python
    cy, cx = se.shape[0] // 2, se.shape[1] // 2
```

Находим центр маски целочисленным делением.

### Строка 35

```python
    offsets = np.argwhere(se) - np.array([cy, cx])
```

Получаем смещения только активных клеток маски.

### Строка 36

```python
    dilation = operation == "dilation"
```

Запоминаем, выполняется ли наращивание.

### Строка 37

```python
    direction = -1 if dilation else 1
```

Для дилатации отражаем смещения, для эрозии оставляем их.

### Строка 38

```python
    result = np.zeros_like(image)
```

Создаём отдельное изображение результата, заполненное False.

### Строка 39

```python
    for y in range(height):
```

Перебираем строки выходного изображения.

### Строка 40

```python
        for x in range(width):
```

Перебираем столбцы выходного изображения.

### Строка 41

```python
            value = not dilation
```

Для ИЛИ начинаем с False, для И — с True.

### Строка 42

```python
            for dy, dx in offsets:
```

Обходим смещения, соответствующие единицам SE.

### Строка 43

```python
                ny, nx = y + direction * dy, x + direction * dx
```

Вычисляем координаты проверяемого соседа.

### Строка 44

```python
                pixel = False
```

За границами изображения всегда считаем фон.

### Строка 45

```python
                if 0 <= ny < height and 0 <= nx < width:
```

Проверяем, попал ли сосед внутрь изображения.

### Строка 46

```python
                    pixel = bool(image[ny, nx])
```

Читаем значение существующего соседа.

### Строка 47

```python
                if dilation and pixel:
```

Для наращивания достаточно хотя бы одного белого соседа.

### Строка 48

```python
                    value = True
```

Делаем выходной пиксель белым.

### Строка 49

```python
                    break
```

Остальных соседей можно не проверять.

### Строка 50

```python
                if not dilation and not pixel:
```

Для эрозии хотя бы один чёрный сосед нарушает условие.

### Строка 51

```python
                    value = False
```

Делаем выходной пиксель чёрным.

### Строка 52

```python
                    break
```

Остальные соседи уже не изменят результат.

### Строка 53

```python
            result[y, x] = value
```

Записываем найденное значение в отдельный массив.

### Строка 54

```python
    return result
```

Возвращаем готовое бинарное изображение.

### Строка 57

```python
def make_demo():
```

Создаём пример, если пользователь ещё не добавил своё изображение.

### Строка 58

```python
    image = np.zeros((128, 160), dtype=np.uint8)
```

Создаём чёрное поле с яркостями от 0 до 255.

### Строка 59

```python
    image[20:90, 20:70] = 255
```

Рисуем белый прямоугольник.

### Строка 60

```python
    image[45:60, 38:52] = 0
```

Делаем в нём чёрное отверстие.

### Строка 61

```python
    yy, xx = np.indices(image.shape)
```

Получаем координаты всех пикселей.

### Строка 62

```python
    image[(yy - 65) ** 2 + (xx - 115) ** 2 <= 25 ** 2] = 255
```

Рисуем белый круг радиуса 25.

### Строка 63

```python
    image[105, 20:140] = 255
```

Добавляем тонкую линию, которая исчезнет при эрозии.

### Строка 64

```python
    image[10, 100] = 255
```

Добавляем одиночный белый пиксель.

### Строка 65

```python
    image[0:12, 140:160] = 255
```

Добавляем объект на границе для проверки обработки края.

### Строка 66

```python
    Image.fromarray(image).save(INPUT)
```

Сохраняем пример как обычный входной PNG.

### Строка 69

```python
def main():
```

Объединяем загрузку, вычисления, сравнение и сохранение.

### Строка 70

```python
    se = validate_se(SE)
```

Проверяем выбранный пользователем структурный элемент.

### Строка 71

```python
    if not INPUT.exists():
```

Если входного файла пока нет, используем демонстрационный пример.

### Строка 72

```python
        make_demo()
```

Создаём и сохраняем изображение с простыми фигурами.

### Строка 73

```python
    with Image.open(INPUT) as source:
```

Открываем изображение и гарантируем закрытие файла.

### Строка 74

```python
        gray = np.array(source.convert("L"))
```

Переводим изображение в оттенки серого.

### Строка 75

```python
    binary = gray >= THRESHOLD
```

Превращаем яркости в бинарную маску объекта.

### Строка 76

```python
    own_d = morphology_manual(binary, se, "dilation")
```

Вычисляем дилатацию вручную.

### Строка 77

```python
    own_e = morphology_manual(binary, se, "erosion")
```

Вычисляем эрозию вручную.

### Строка 78

```python
    ref_d = ndimage.binary_dilation(binary, structure=se, iterations=1, border_value=0, origin=0)
```

Считаем эталон дилатации с теми же параметрами.

### Строка 79

```python
    ref_e = ndimage.binary_erosion(binary, structure=se, iterations=1, border_value=0, origin=0)
```

Считаем эталон эрозии с теми же параметрами.

### Строка 80

```python
    diff_d = ref_d.astype(np.int16) - own_d.astype(np.int16)
```

Вычитаем свой результат из библиотечного без переполнения uint8.

### Строка 81

```python
    diff_e = ref_e.astype(np.int16) - own_e.astype(np.int16)
```

Аналогично вычисляем знаковую разность для эрозии.

### Строка 82

```python
    for name, diff in (("dilation", diff_d), ("erosion", diff_e)):
```

Обрабатываем обе карты различий.

### Строка 83

```python
        print(f"{name}: different pixels = {np.count_nonzero(diff)}")
```

Печатаем число несовпадающих пикселей.

### Строка 84

```python
        print("First mismatches (row, col):", np.argwhere(diff != 0)[:10].tolist())
```

Показываем координаты первых десяти ошибок, если они есть.

### Строка 85

```python
        np.save(BASE / f"{name}_difference.npy", diff)
```

Сохраняем точные значения -1, 0, 1.

### Строка 86

```python
        Image.fromarray(((diff != 0) * 255).astype(np.uint8)).save(BASE / f"{name}_mismatch.png")
```

Сохраняем белые отметки несовпадений на чёрном фоне.

### Строка 87

```python
    for name, data in (("binary", binary), ("dilation_manual", own_d), ("erosion_manual", own_e)):
```

Перечисляем изображения для отдельных PNG.

### Строка 88

```python
        Image.fromarray((data * 255).astype(np.uint8)).save(BASE / f"{name}.png")
```

Превращаем False/True в чёрный/белый и сохраняем.

### Строка 89

```python
    panels = [(binary, "Вход: бинарное"), (own_d, "Дилатация: вручную"), (ref_d, "Дилатация: SciPy"), (diff_d, "Разность: дилатация"), (se, "Структурный элемент"), (own_e, "Эрозия: вручную"), (ref_e, "Эрозия: SciPy"), (diff_e, "Разность: эрозия")]
```

Задаём содержимое восьми панелей.

### Строка 90

```python
    fig, axes = plt.subplots(2, 4, figsize=(15, 7))
```

Создаём сетку из двух строк и четырёх столбцов.

### Строка 91

```python
    for ax, (data, title) in zip(axes.flat, panels):
```

Сопоставляем каждой панели её массив и заголовок.

### Строка 92

```python
        difference = title.startswith("Разность")
```

Определяем, рисуем ли знаковую разность.

### Строка 93

```python
        ax.imshow(data, cmap="bwr" if difference else "gray", vmin=-1 if difference else 0, vmax=1, interpolation="nearest")
```

Для разности: синий -1, белый 0, красный +1; для изображений: чёрный 0, белый 1.

### Строка 94

```python
        ax.set_title(title)
```

Подписываем панель.

### Строка 95

```python
        ax.axis("off")
```

Убираем координатные оси с обзорного рисунка.

### Строка 96

```python
        if title == "Структурный элемент":
```

Для SE дополнительно показываем значения клеток.

### Строка 97

```python
            for (row, col), active in np.ndenumerate(se):
```

Перебираем все клетки маски с их координатами.

### Строка 98

```python
                ax.text(col, row, str(int(active)), ha="center", va="center", color="black" if active else "white", fontsize=8)
```

Печатаем 0 или 1 контрастным цветом.

### Строка 99

```python
    fig.suptitle("Разность = SciPy − вручную: синий −1, белый 0, красный +1")
```

Объясняем цвета карт различий.

### Строка 100

```python
    fig.tight_layout()
```

Размещаем панели и подписи без наложений.

### Строка 101

```python
    fig.savefig(BASE / "comparison.png", dpi=150)
```

Сохраняем общий рисунок для отчёта.

### Строка 102

```python
    plt.close(fig)
```

Освобождаем ресурсы рисунка.

### Строка 105

```python
if __name__ == "__main__":
```

Выполняем main только при запуске файла, а не при импорте.

### Строка 106

```python
    main()
```

Запускаем программу.


