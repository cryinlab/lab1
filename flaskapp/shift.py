from PIL import Image
import numpy as np
# чтобы matplotlib работал без окна (на сервере)
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


# сдвиг одной рамки (замкнутой прямоугольной составляющей) на n пикселей
# k - номер рамки, 0 - самая внешняя
def shift_frame(img, k, n):
    h = img.shape[0]
    w = img.shape[1]
    top = k
    left = k
    bottom = h - 1 - k
    right = w - 1 - k
    # если рамка - это одна строка или один столбец
    if top == bottom:
        line = img[top, left:right + 1].copy()
        s = n % len(line)
        img[top, left:right + 1] = np.roll(line, s, axis=0)
        return
    if left == right:
        line = img[top:bottom + 1, left].copy()
        s = n % len(line)
        img[top:bottom + 1, left] = np.roll(line, s, axis=0)
        return
    # собираем пиксели рамки по часовой стрелке:
    # верхняя строка слева направо, правый столбец сверху вниз,
    # нижняя строка справа налево, левый столбец снизу вверх
    t = img[top, left:right + 1]
    r = img[top + 1:bottom + 1, right]
    b = img[bottom, left:right][::-1]
    l = img[top + 1:bottom, left][::-1]
    frame = np.concatenate((t, r, b, l), axis=0)
    # длина рамки - это максимальный циклический сдвиг по кругу,
    # поэтому берем остаток от деления, сдвиг не будет больше длины рамки
    s = n % len(frame)
    frame = np.roll(frame, s, axis=0)
    # записываем сдвинутые пиксели обратно на те же места
    i = 0
    img[top, left:right + 1] = frame[i:i + len(t)]
    i = i + len(t)
    img[top + 1:bottom + 1, right] = frame[i:i + len(r)]
    i = i + len(r)
    img[bottom, left:right] = frame[i:i + len(b)][::-1]
    i = i + len(b)
    img[top + 1:bottom, left] = frame[i:i + len(l)][::-1]


# сдвиг всех рамок от внешней до внутренней части
def shift_array(img, n):
    img = img.copy()
    h = img.shape[0]
    w = img.shape[1]
    # количество рамок
    count = (min(h, w) + 1) // 2
    for k in range(count):
        shift_frame(img, k, n)
    return img


# читаем картинку, сдвигаем и сохраняем результат
def shift_image(filename, newfilename, n):
    img = Image.open(filename).convert('RGB')
    # большие картинки уменьшаем, иначе бесплатный сервер не успевает
    # обработать их и выдает ошибку 502
    if max(img.size) > 800:
        img.thumbnail((800, 800))
        # сохраняем уменьшенную картинку вместо исходной
        img.save(filename)
    arr = np.array(img)
    newarr = shift_array(arr, n)
    Image.fromarray(newarr).save(newfilename)


# график распределения цветов для исходного изображения
def draw_hist(filename, histname):
    img = Image.open(filename).convert('RGB')
    arr = np.array(img)
    plt.figure(figsize=(6, 4))
    colors = ['red', 'green', 'blue']
    for i in range(3):
        plt.hist(arr[:, :, i].ravel(), bins=256, range=(0, 256),
                 color=colors[i], alpha=0.5, label=colors[i])
    plt.title('Распределение цветов исходного изображения')
    plt.xlabel('Значение цвета')
    plt.ylabel('Количество пикселей')
    plt.legend()
    plt.tight_layout()
    plt.savefig(histname)
    plt.close()
