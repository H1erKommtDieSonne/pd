"""Проверяем края, произвольные маски и совпадение со SciPy."""
import numpy as np
from scipy import ndimage
from morphology import morphology_manual

rng = np.random.default_rng(42)
count = 0
for shape in ((1, 1), (2, 3), (9, 11)):
    images = [np.zeros(shape, bool), np.ones(shape, bool)]
    images.extend(rng.random(shape) > 0.5 for _ in range(8))
    for se_shape in ((1, 1), (3, 3), (3, 5), (7, 7)):
        masks = [np.ones(se_shape, bool)]
        for _ in range(8):
            mask = rng.random(se_shape) > 0.5
            if not mask.any():
                mask[0, 0] = True
            masks.append(mask)
        for image in images:
            for se in masks:
                for operation in ("dilation", "erosion"):
                    actual = morphology_manual(image, se, operation)
                    expected = getattr(ndimage, f"binary_{operation}")(
                        image, structure=se, iterations=1, border_value=0, origin=0
                    )
                    np.testing.assert_array_equal(actual, expected)
                    count += 1

# Независимый пример: единица SE справа должна наращивать объект вправо.
point = np.zeros((5, 5), bool)
point[2, 2] = True
se = np.array([[0, 0, 0], [0, 1, 1], [0, 0, 0]], bool)
expected = point.copy()
expected[2, 3] = True
np.testing.assert_array_equal(morphology_manual(point, se, "dilation"), expected)
np.testing.assert_array_equal(morphology_manual(expected, se, "erosion"), point)
print(f"Passed: {count} comparisons with SciPy and 2 independent checks")
