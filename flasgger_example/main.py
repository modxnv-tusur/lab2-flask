# Подключение библиотек Flask и Blueprint.
from flask import Flask, jsonify, Blueprint

# Подключение автоматической документации Swagger.
from flasgger import Swagger

# Подключение отдельной части веб-сервиса.
from sitepart.sitepart import sitepart

# Создание приложения Flask.
app = Flask(__name__)

# Инициализация Swagger.
swagger = Swagger(app)

# Создание основного Blueprint.
main = Blueprint(
    "/",
    __name__,
    template_folder="templates",
    static_folder="static"
)


# Получение информации о приложении.
@main.route("/info/<about>/")
def info(about):
    """Example endpoint returning about info
    This is using docstrings for specifications.
    ---
    parameters:
      - name: about
        in: path
        type: string
        enum: ['all', 'version', 'author', 'year']
        required: true
        default: all
    definitions:
      About:
        type: string
    responses:
      200:
        description: A string
        schema:
          $ref: '#/definitions/About'
        examples:
          version: '1.0'
    """

    all_info = {
        "all": "main_author 1.0 2020",
        "version": "1.0",
        "author": "main_author",
        "year": "2020"
    }

    result = {about: all_info[about]}

    return jsonify(result)


# Регистрация Blueprint.
app.register_blueprint(main, url_prefix="/")
app.register_blueprint(sitepart, url_prefix="/sitepart")


# Запуск приложения в режиме отладки.
if __name__ == "__main__":
    app.run(debug=True)
