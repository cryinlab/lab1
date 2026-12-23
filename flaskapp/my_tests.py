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


# дополнительное задание: метка времени меняет только угол картинки
def test_timestamp():
    from PIL import Image
    img = np.zeros((200, 300, 3), dtype=np.uint8) + 128
    Image.fromarray(img).save('test_ts.png')
    text = sh.add_timestamp('test_ts.png', 'bottom_right')
    new = np.array(Image.open('test_ts.png'))
    # размер не поменялся, текст метки - дата и время
    assert new.shape == img.shape
    assert len(text) == len('10.12.2026 12:00:00')
    # левый верхний угол не тронут, а правый нижний изменился
    assert (new[:20, :20] == 128).all()
    assert not (new[-20:, -100:] == 128).all()


# верификация: хэш в заголовке совпадает с хэшем нормализованной страницы
def test_verify():
    import hashlib
    from some_app import app, normalize_html, VERIFY_TOKEN
    r = app.test_client().get('/verify')
    assert r.status_code == 200
    body = r.get_data(as_text=True)
    assert VERIFY_TOKEN in body
    h = hashlib.sha256(normalize_html(body).encode('utf-8')).hexdigest()
    assert r.headers['X-Verify-Hash'] == h


# большая картинка: исходный файл не перезаписывается уменьшенной копией
def test_original_kept():
    from PIL import Image
    Image.new('RGB', (1000, 900), (10, 20, 30)).save('test_big.png')
    sh.shift_image('test_big.png', 'test_big_new.png', 5)
    assert Image.open('test_big.png').size == (1000, 900)
    assert max(Image.open('test_big_new.png').size) == 800


# испорченный файл с расширением png: вместо ошибки 500 понятное сообщение
def test_bad_file():
    import io
    from some_app import app
    app.config['WTF_CSRF_ENABLED'] = False
    app.config['TESTING'] = True
    data = {'upload': (io.BytesIO(b'not an image'), 'bad.png'), 'shift': '5', 'position': 'bottom_right'}
    r = app.test_client().post('/shift', data=data, content_type='multipart/form-data')
    assert r.status_code == 200
    assert 'Не удалось обработать файл' in r.get_data(as_text=True)
