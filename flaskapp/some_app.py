from flask import Flask
from flask import render_template
import os

app = Flask(__name__)


# декоратор для вывода страницы по умолчанию
@app.route("/")
def hello():
    return " <html><head></head> <body> Hello World! <a href='shift'>Лабораторная работа 1, вариант 20</a> </body></html>"


# модули работы с формами и полями в формах
from flask_wtf import FlaskForm, RecaptchaField
from wtforms import IntegerField, SubmitField, BooleanField, SelectField
# модули валидации полей формы
from wtforms.validators import InputRequired, NumberRange
from flask_wtf.file import FileField, FileAllowed, FileRequired

# используем csrf токен
SECRET_KEY = 'secret'
app.config['SECRET_KEY'] = SECRET_KEY
# используем капчу и полученные секретные ключи с сайта Google
app.config['RECAPTCHA_USE_SSL'] = False
app.config['RECAPTCHA_PUBLIC_KEY'] = '6LeuMkQuAAAAANdNAAZ6GO_BIbPFvZb65dVB55F4'
app.config['RECAPTCHA_PRIVATE_KEY'] = '6LeuMkQuAAAAAEc3tC4V-_6zfmZGkzDsb5sBf8Qn'
app.config['RECAPTCHA_OPTIONS'] = {'theme': 'white'}

# обязательно добавить для работы со стандартными шаблонами
from flask_bootstrap import Bootstrap
bootstrap = Bootstrap(app)


# создаем форму для загрузки файла
class ShiftForm(FlaskForm):
    # поле загрузки файла, валидатор укажет загрузить картинку
    upload = FileField('Загрузите изображение', validators=[
        FileRequired(),
        FileAllowed(['jpg', 'png', 'jpeg'], 'Только картинки!')])
    # поле для ввода сдвига в пикселях
    shift = IntegerField('Сдвиг (в пикселях)', validators=[
        InputRequired(),
        NumberRange(min=0, message='Сдвиг должен быть не меньше 0')])
    # дополнительное задание: метка времени на новой картинке
    timestamp = BooleanField('Добавить метку времени на новое изображение')
    # где поставить метку времени
    position = SelectField('Положение метки времени', choices=[
        ('bottom_right', 'Справа внизу'),
        ('bottom_left', 'Слева внизу'),
        ('top_right', 'Справа вверху'),
        ('top_left', 'Слева вверху')])
    # поле формы с капчей
    recaptcha = RecaptchaField()
    # кнопка submit
    submit = SubmitField('Отправить')


# модуль проверки и преобразования имени файла
from werkzeug.utils import secure_filename
# наш модуль с обработкой изображения
import shift as sh


# метод обработки запроса GET и POST от клиента
@app.route("/shift", methods=['GET', 'POST'])
def shift():
    # создаем объект формы
    form = ShiftForm()
    # обнуляем переменные, передаваемые в шаблон
    filename = None
    newfilename = None
    histname = None
    error = None
    # проверяем нажатие сабмит и валидацию введенных данных
    if form.validate_on_submit():
        name = secure_filename(form.upload.data.filename)
        # сохраняем загруженный файл в папку static
        filename = os.path.join('./static', name)
        form.upload.data.save(filename)
        newfilename = os.path.join('./static', 'shift_' + name)
        histname = os.path.join('./static', 'hist_' + name + '.png')
        try:
            # делаем сдвиг рамок и сохраняем новую картинку
            sh.shift_image(filename, newfilename, form.shift.data)
            # если стоит галочка - добавляем метку времени на новую картинку
            if form.timestamp.data:
                sh.add_timestamp(newfilename, form.position.data)
            # рисуем график распределения цветов исходной картинки
            sh.draw_hist(filename, histname)
        except Exception:
            # файл с расширением картинки, но испорченный -
            # вместо ошибки 500 показываем понятное сообщение
            error = 'Не удалось обработать файл. Возможно, он поврежден или это не картинка.'
            filename = None
            newfilename = None
            histname = None
    # передаем форму и имена файлов в шаблон
    return render_template('shift.html', form=form, image_name=filename,
                           new_image_name=newfilename, hist_name=histname,
                           error=error)


# верификация (задание преподавателя)
import hashlib
import re
from datetime import date
from flask import make_response

VERIFY_TOKEN = 'TUSUR-RUDNITSKAYA-20261221-7EEE8E4B'


def normalize_html(html: str) -> str:
    """Приводит HTML к каноническому виду для хэширования.
    Правила нормализации:
    1. Убираем пробелы в начале и конце каждой строки (strip)
    2. Убираем пустые строки
    3. Заменяем все последовательности пробелов на один пробел
    4. Объединяем строки одинарным \\n
    """
    lines = [line.strip() for line in html.split('\n')]
    lines = [line for line in lines if line]
    lines = [re.sub(r'\s+', ' ', line) for line in lines]
    return '\n'.join(lines)


@app.route('/verify')
def verify():
    today = date.today().isoformat()
    html = f'''
<html>
<head><title>Verification</title></head>
<body>
<h1>Verification</h1>
<p>Token: {VERIFY_TOKEN}</p>
<p>Date: {today}</p>
</body>
</html>
'''
    normalized = normalize_html(html)
    body_hash = hashlib.sha256(normalized.encode('utf-8')).hexdigest()
    response = make_response(html)
    response.headers['X-Verify-Hash'] = body_hash
    return response


if __name__ == "__main__":
    app.run(host='127.0.0.1', port=5000)
