print("Hello world")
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
from wtforms import IntegerField, SubmitField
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
    # проверяем нажатие сабмит и валидацию введенных данных
    if form.validate_on_submit():
        name = secure_filename(form.upload.data.filename)
        # сохраняем загруженный файл в папку static
        filename = os.path.join('./static', name)
        form.upload.data.save(filename)
        # делаем сдвиг рамок и сохраняем новую картинку
        newfilename = os.path.join('./static', 'shift_' + name)
        sh.shift_image(filename, newfilename, form.shift.data)
        # рисуем график распределения цветов исходной картинки
        histname = os.path.join('./static', 'hist_' + name + '.png')
        sh.draw_hist(filename, histname)
    # передаем форму и имена файлов в шаблон
    return render_template('shift.html', form=form, image_name=filename,
                           new_image_name=newfilename, hist_name=histname)


if __name__ == "__main__":
    app.run(host='127.0.0.1', port=5000)
