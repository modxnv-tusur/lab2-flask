from flask import Blueprint
from flask_restplus import Api

# Создание Blueprint для отдельной части приложения.
templ = Blueprint(
    "templ",
    __name__,
    template_folder="templates",
    static_folder="static"
)

# Подключение API к Blueprint.
api = Api(templ)


# Возвращение демонстрационной страницы.
@templ.route("/")
def index():
    return "template"
