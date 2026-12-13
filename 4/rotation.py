from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

BASE = Path(__file__).resolve().parent
P = np.array([1., 0.5, 0.])
V = np.array([1., 2., 3.])
ANGLE = 60


def translation(p):
    matrix = np.eye(4)
    matrix[:3, 3] = p
    return matrix


def rotation(axis, angle):
    c, s = np.cos(angle), np.sin(angle)
    matrix = np.eye(4)
    if axis == 'y':
        matrix[:3, :3] = [[c, 0, s], [0, 1, 0], [-s, 0, c]]
    elif axis == 'z':
        matrix[:3, :3] = [[c, -s, 0], [s, c, 0], [0, 0, 1]]
    else:
        raise ValueError('Используются оси y и z')
    return matrix


def rotation_about_line(p, v, angle):
    p, v = np.asarray(p, dtype=float), np.asarray(v, dtype=float)
    if p.shape != (3,) or v.shape != (3,) or not np.isfinite([p, v]).all():
        raise ValueError('Нужны два конечных трёхмерных вектора')
    length = np.linalg.norm(v)
    if length == 0:
        raise ValueError('Направление не может быть нулевым')
    v = v / length
    alpha = np.arctan2(v[1], v[0])
    beta = np.arctan2(np.hypot(v[0], v[1]), v[2])
    align = rotation('y', -beta) @ rotation('z', -alpha)
    return translation(p) @ align.T @ rotation('z', angle) @ align @ translation(-p)


def transform(points, matrix):
    homogeneous = np.column_stack((points, np.ones(len(points))))
    return (matrix @ homogeneous.T).T[:, :3]


def main():
    output = BASE / 'results'
    output.mkdir(exist_ok=True)
    points = np.array([[x, y, z] for x in (2., 3.) for y in (1., 2.) for z in (0., 1.)])
    matrix = rotation_about_line(P, V, np.deg2rad(ANGLE))
    rotated = transform(points, matrix)
    direction = V / np.linalg.norm(V)
    axis = P + np.array([-3., 4.])[:, None] * direction
    np.testing.assert_allclose(transform(axis, matrix), axis, atol=1e-12)
    np.testing.assert_allclose(matrix[:3, :3].T @ matrix[:3, :3], np.eye(3), atol=1e-12)
    np.testing.assert_allclose(np.linalg.det(matrix[:3, :3]), 1, atol=1e-12)
    np.testing.assert_allclose(transform(rotated, rotation_about_line(P, V, -np.deg2rad(ANGLE))), points, atol=1e-12)
    np.savetxt(output / 'matrix.txt', matrix, fmt='%.8f')
    np.savetxt(output / 'vertices.csv', np.column_stack((points, rotated)), delimiter=',', header='x,y,z,x_rot,y_rot,z_rot', comments='')
    fig = plt.figure(figsize=(9, 8))
    ax = fig.add_subplot(projection='3d')
    for vertices, color, label in [(points, 'royalblue', 'Исходный куб'), (rotated, 'darkorange', 'После поворота')]:
        ax.scatter(*vertices.T, color=color, label=label)
        for i in range(8):
            for j in range(i + 1, 8):
                if np.count_nonzero(points[i] != points[j]) == 1:
                    ax.plot(*vertices[[i, j]].T, color=color)
    ax.plot(*axis.T, color='black', linestyle='--', label='Прямая L')
    ax.scatter(*P, color='red', label='Точка P')
    ax.quiver(*P, *direction, color='red', length=1.5)
    all_points = np.vstack((points, rotated, axis))
    center = (all_points.min(axis=0) + all_points.max(axis=0)) / 2
    radius = np.ptp(all_points, axis=0).max() / 2 + .3
    ax.set(xlim=(center[0]-radius, center[0]+radius), ylim=(center[1]-radius, center[1]+radius), zlim=(center[2]-radius, center[2]+radius), xlabel='X', ylabel='Y', zlabel='Z', title=f'Поворот вокруг произвольной прямой на {ANGLE}°')
    ax.set_box_aspect((1, 1, 1))
    ax.legend()
    fig.tight_layout()
    fig.savefig(output / 'rotation.png', dpi=160)
    plt.close(fig)
    print('Проверены: неподвижность оси, ортогональность, определитель +1, обратный поворот.')
    print(matrix)


if __name__ == '__main__':
    main()
