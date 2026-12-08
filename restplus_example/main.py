from flask import Flask
from flask_restplus import Api, Resource, fields, reqparse
from random import random

from part.part import api as partns1
from part.parttmpl import templ

# Создание приложения Flask.
app = Flask(__name__)

# Инициализация REST API.
api = Api(app=app)

# Создание основного пространства имен.
name_space = api.namespace(
    "main",
    description="Main APIs"
)


@name_space.route("/")
class MainClass(Resource):

    # Обработка GET-запроса.
    def get(self):
        return {"status": "Got new data"}

    # Обработка POST-запроса.
    def post(self):
        return {"status": "Posted new data"}


# Подключение пространства имен из модуля part.py.
api.add_namespace(partns1)

# Регистрация Blueprint.
app.register_blueprint(templ, url_prefix="/templ")

# Определение модели данных массива.
list_ = api.model("list", {
    "len": fields.String(
        required=True,
        description="Size of array"
    ),
    "array": fields.List(
        fields.String,
        required=True,
        description="Some array"
    ),
})

# Массив, хранящийся в оперативной памяти.
allarray = ["1"]

# Создание пространства имен для работы с массивами.
name_space1 = api.namespace(
    "list",
    description="list APIs"
)


@name_space1.route("/")
class ListClass(Resource):

    @name_space1.doc("")
    @name_space1.marshal_with(list_)
    def get(self):
        """Получение всего хранимого массива"""
        return {
            "len": str(len(allarray)),
            "array": allarray
        }

    @name_space1.doc("")
    @name_space1.expect(list_)
    @name_space1.marshal_with(list_)
    def post(self):
        """Создание массива"""
        global allarray

        # Получение массива из тела запроса.
        allarray = api.payload["array"]

        # Возвращение нового массива клиенту.
        return {
            "len": str(len(allarray)),
            "array": allarray
        }

# Модель данных для минимального и максимального значений.
minmax = api.model("minmax", {
    "min": fields.String,
    "max": fields.String
}, required=True, description="two values")


# Получение минимального и максимального значений массива.
@name_space1.route("/minmax")
class MinMaxClass(Resource):

    @name_space1.doc("")
    @name_space1.marshal_with(minmax)
    def get(self):
        """Получение максимума и минимума массива"""
        return {
            "min": min(allarray),
            "max": max(allarray)
        }


# Описание параметров GET-запроса.
reqp = reqparse.RequestParser()

reqp.add_argument("len", type=int, required=False)
reqp.add_argument("minval", type=float, required=False)
reqp.add_argument("maxval", type=float, required=False)


# Генерация массива случайных значений.
@name_space1.route("/makerand")
class MakeArrayClass(Resource):

    @name_space1.doc("")
    @name_space1.expect(reqp)
    @name_space1.marshal_with(list_)
    def get(self):
        """Возвращение массива случайных значений от min до max"""

        # Получение параметров запроса.
        args = reqp.parse_args()

        # Генерация массива случайных чисел.
        array = [
            random() * (args["maxval"] - args["minval"])
            + args["minval"]
            for i in range(args["len"])
        ]

        return {
            "len": args["len"],
            "array": array
        }

# Запуск приложения Flask в режиме отладки.
if __name__ == "__main__":
    app.run(debug=True)
