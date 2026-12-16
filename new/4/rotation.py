
# Прямая задана точкой P и направлением v Угол поворота phi
# Матрицу собираем из простых матриц переносов и поворотов вокруг осей
import os
import numpy as np
import matplotlib.pyplot as plt


os.chdir(os.path.dirname(os.path.abspath(__file__)))

P =np.array([1.0, 0.5, 0.0])   # точка на прямой
v = np.array([1.0, 2.0, 3.0])   # направление прямой
phi = np.radians(60)    # угол поворота



# Точка (x, y, z) записывается как (x, y, z, 1)
# Четвёртая единица нужна чтобы перенос тоже стал умножением на матрицу

def translate(dx, dy, dz):
    return np.array([
        [1, 0, 0, dx],
        [0, 1, 0, dy],
        [0, 0, 1, dz],
        [0, 0, 0, 1],
    ])


def rotate_y(a):
    c = np.cos(a)
    s = np.sin(a)
    return np.array([
        [c, 0, s, 0],
        [0, 1, 0, 0],
        [-s, 0, c, 0],
        [0, 0, 0, 1],
    ])


def rotate_z(a):
    c = np.cos(a)
    s = np.sin(a)
    return np.array([
        [c, -s, 0, 0],
        [s, c, 0, 0],
        [0, 0, 1, 0],
        [0, 0, 0, 1],
    ])


# атрица поворота вокруг прямой
v = v / np.linalg.norm(v)   # делаем вектор единичным
vx, vy, vz = v

alpha = np.arctan2(vy, vx)  # угол проекции v на плоскость xy с осью x
beta = np.arctan2(np.sqrt(vx**2 + vy**2), vz)  # угол между v и осью z

T1 = translate(-P[0], -P[1], -P[2])  #переносим P в начало координат
R1 = rotate_z(-alpha)                #поворачиваем вокруг z те v ложится в плоскость xz
R2 = rotate_y(-beta)                 #поворачиваем вокруг y т е v совпадает с осью z
R = rotate_z(phi)                    #сам поворот на phi вокруг оси z
R2_back = rotate_y(beta)             #возвращаем обратно
R1_back = rotate_z(alpha)
T1_back = translate(P[0], P[1], P[2])

# Матрицы применяются справа налево
M = T1_back @ R1_back @ R2_back @ R @ R2 @ R1 @ T1

np.set_printoptions(precision=4, suppress=True)
print("Итоговая матрица M")
print(M)


def apply(M, point):
    # умножаем матрицу на точку (x, y, z, 1) и возвращаем (x, y, z)
    p = np.array([point[0], point[1], point[2], 1.0])
    q = M @ p
    return q[:3]



v4 = np.array([vx, vy, vz, 0.0])
print("v после выравнивания ", (R2 @ R1 @ v4)[:3])          #ждем 0 0 1


Q = P + 2 * v
print("точка на прямой до ", Q, " после ", apply(M, Q))

M_test = rotate_z(np.radians(90))
print("поворот 1 0 0 на 90 градумов по z", apply(M_test, [1, 0, 0]))        #дем 0 1 0



cube = [
    [2, 1, 0], [3, 1, 0], [3, 2, 0], [2, 2, 0],
    [2, 1, 1], [3, 1, 1], [3, 2, 1], [2, 2, 1],
]
edges = [
    [0, 1], [1, 2], [2, 3], [3, 0],
    [4, 5], [5, 6], [6, 7], [7, 4],
    [0, 4], [1, 5], [2, 6], [3, 7],
]

new_cube = []
for point in cube:
    new_cube.append(apply(M, point))

fig = plt.figure(figsize=(8, 8))
ax = fig.add_subplot(projection="3d")


for a, b in edges:
    ax.plot([cube[a][0], cube[b][0]], [cube[a][1], cube[b][1]], [cube[a][2], cube[b][2]], color="blue")
    ax.plot([new_cube[a][0], new_cube[b][0]], [new_cube[a][1], new_cube[b][1]],
            [new_cube[a][2], new_cube[b][2]], color="orange")


start = P - 2 * v
end = P + 3 * v
ax.plot([start[0], end[0]], [start[1], end[1]], [start[2], end[2]], "k--", label="прямая L")


ax.scatter(P[0], P[1], P[2], color="red", s=50, label="точка P")
ax.quiver(P[0], P[1], P[2], v[0], v[1], v[2], color="red", label="вектор v")


ax.quiver(0, 0, 0, 1, 0, 0, color="gray")
ax.quiver(0, 0, 0, 0, 1, 0, color="gray")
ax.quiver(0, 0, 0, 0, 0, 1, color="gray")


ax.plot([], [], color="blue", label="куб до поворота")
ax.plot([], [], color="orange", label="куб после поворота")

ax.set_xlim(-1, 4)
ax.set_ylim(-1, 4)
ax.set_zlim(-1, 4)
ax.set_box_aspect((1, 1, 1))
ax.set_xlabel("X")
ax.set_ylabel("Y")
ax.set_zlabel("Z")
ax.set_title("Поворот вокруг прямой  l на 60 градусов")
ax.legend()
plt.savefig("rotation.png")
plt.show()
