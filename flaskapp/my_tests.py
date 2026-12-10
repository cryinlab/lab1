import numpy as np
import shift as sh


# картинка 4x4, внешняя рамка из 12 пикселей и внутренняя из 4
def make_img():
    return np.arange(16).reshape(4, 4)


# сдвиг на 0 ничего не меняет
def test1():
    img = make_img()
    assert (sh.shift_array(img, 0) == img).all()


# сдвиг на длину рамки возвращает рамку на место,
# внешняя рамка 12 пикселей, внутренняя 4, значит 12 подходит для обеих
def test2():
    img = make_img()
    assert (sh.shift_array(img, 12) == img).all()


# сдвиг на 1: проверяем углы внешней рамки и внутреннюю часть
def test3():
    img = make_img()
    new = sh.shift_array(img, 1)
    # в левый верхний угол приехал пиксель снизу из левого столбца
    assert new[0, 0] == img[1, 0]
    # в правый верхний угол приехал пиксель слева
    assert new[0, 3] == img[0, 2]
    # внутренняя часть 2x2 тоже сдвинулась
    assert new[1, 1] == img[2, 1]
    assert new[1, 2] == img[1, 1]
