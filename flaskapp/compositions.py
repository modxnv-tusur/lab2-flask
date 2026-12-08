from flask_restplus import Namespace, Resource, fields, reqparse
from flask_restplus import Namespace, Resource, fields
from data import COMPOSITIONS

# Пространство имен для работы с музыкальными произведениями.
api = Namespace(
    "compositions",
    description="Музыкальные произведения"
)

# Модель данных для добавления и обновления произведений.
composition_input = api.model("CompositionInput", {
    "title": fields.String(
        required=True,
        description="Название произведения"
    ),
    "artist": fields.String(
        required=True,
        description="Исполнитель"
    ),
    "genre": fields.String(
        required=True,
        description="Жанр"
    ),
    "duration": fields.Integer(
        required=True,
        min=1,
        description="Длительность в секундах"
    ),
    "year": fields.Integer(
        required=True,
        min=1,
        description="Год выпуска"
    ),
    "bpm": fields.Integer(
        required=True,
        min=1,
        description="Темп в ударах в минуту"
    )
})

# Модель данных для возвращаемых записей.
# Идентификатор назначается сервером.
composition_model = api.inherit(
    "Composition",
    composition_input,
    {
        "id": fields.Integer(
            required=True,
            description="Идентификатор произведения"
        )
    }
)


# Допустимые поля сортировки.
SORT_FIELDS = (
    "id", "title", "artist", "genre",
    "duration", "year", "bpm"
)

# Параметры сортировки списка произведений.
sort_parser = reqparse.RequestParser()

sort_parser.add_argument(
    "sort",
    type=str,
    choices=SORT_FIELDS,
    default="id",
    location="args",
    help="Поле сортировки"
)

sort_parser.add_argument(
    "order",
    type=str,
    choices=("asc", "desc"),
    default="asc",
    location="args",
    help="Направление сортировки"
)

# Получение списка и добавление музыкальных произведений.
@api.route("/")
class CompositionList(Resource):

    @api.marshal_list_with(composition_model)
    def get(self):
        """Получение списка музыкальных произведений"""
        return COMPOSITIONS
    @api.expect(sort_parser)
    @api.marshal_list_with(composition_model)
    @api.response(400, "Некорректные параметры сортировки")
    def get(self):
        """Получение списка музыкальных произведений"""

        # Получение параметров запроса.
        args = sort_parser.parse_args()

        sort_field = args["sort"]
        reverse = args["order"] == "desc"

        # Сортировка без изменения исходного списка.
        return sorted(
            COMPOSITIONS,
            key=lambda item: item[sort_field],
            reverse=reverse
        )

    @api.expect(composition_input, validate=True)
    @api.marshal_with(composition_model, code=201)
    @api.response(400, "Некорректные входные данные")
    def post(self):
        """Добавление музыкального произведения"""

        # Получение данных из тела запроса.
        payload = api.payload

        # Формирование идентификатора новой записи.
        new_id = max(
            (item["id"] for item in COMPOSITIONS),
            default=0
        ) + 1

        # Формирование новой записи.
        composition = {
            "id": new_id,
            "title": payload["title"],
            "artist": payload["artist"],
            "genre": payload["genre"],
            "duration": payload["duration"],
            "year": payload["year"],
            "bpm": payload["bpm"]
        }

        # Добавление записи в общий список.
        COMPOSITIONS.append(composition)

        # Возвращение созданной записи и HTTP-кода 201.
        return composition, 201

# Получение музыкального произведения по идентификатору.
@api.route("/<int:id>")
@api.param("id", "Идентификатор произведения")
class CompositionItem(Resource):

    @api.marshal_with(composition_model)
    @api.response(404, "Произведение не найдено")
    def get(self, id):
        """Получение произведения по идентификатору"""

        # Поиск произведения в списке.
        for composition in COMPOSITIONS:
            if composition["id"] == id:
                return composition

        # Если запись отсутствует, возвращаем HTTP 404.
        api.abort(404, "Произведение не найдено")

    @api.expect(composition_input, validate=True)
    @api.marshal_with(composition_model)
    @api.response(400, "Некорректные входные данные")
    @api.response(404, "Произведение не найдено")
    def put(self, id):
        """Обновление музыкального произведения"""

        # Получение входных данных.
        payload = api.payload

        # Поиск записи по идентификатору.
        for composition in COMPOSITIONS:
            if composition["id"] == id:

                # Обновление полей существующей записи.
                composition.update({
                    "title": payload["title"],
                    "artist": payload["artist"],
                    "genre": payload["genre"],
                    "duration": payload["duration"],
                    "year": payload["year"],
                    "bpm": payload["bpm"]
                })

                # Возвращение обновленной записи.
                return composition, 200

        # Обработка отсутствующей записи.
        api.abort(404, "Произведение не найдено")


    @api.response(204, "Произведение удалено")
    @api.response(404, "Произведение не найдено")
    def delete(self, id):
        """Удаление музыкального произведения"""

        # Поиск записи по идентификатору.
        for composition in COMPOSITIONS:
            if composition["id"] == id:

                # Удаление найденной записи из списка.
                COMPOSITIONS.remove(composition)

                # Возвращение ответа без содержимого.
                return "", 204

        # Обработка отсутствующей записи.
        api.abort(404, "Произведение не найдено")

# Числовые поля, доступные для расчета статистики.
NUMERIC_FIELDS = ("id", "duration", "year", "bpm")

# Параметры статистического запроса.
statistics_parser = reqparse.RequestParser()

statistics_parser.add_argument(
    "field",
    type=str,
    choices=NUMERIC_FIELDS,
    required=True,
    location="args",
    help="Числовое поле для расчета статистики"
)

# Модель результата статистических вычислений.
statistics_model = api.model("Statistics", {
    "field": fields.String(
        description="Название числового поля"
    ),
    "count": fields.Integer(
        description="Количество записей"
    ),
    "min": fields.Integer(
        description="Минимальное значение"
    ),
    "max": fields.Integer(
        description="Максимальное значение"
    ),
    "avg": fields.Float(
        description="Среднее арифметическое"
    )
})


# Получение статистики по числовому полю.
@api.route("/statistics")
class CompositionStatistics(Resource):

    @api.expect(statistics_parser)
    @api.marshal_with(statistics_model)
    @api.response(400, "Некорректное числовое поле")
    @api.response(404, "Список произведений пуст")
    def get(self):
        """Расчет статистических показателей"""

        # Получение имени числового поля.
        args = statistics_parser.parse_args()
        field = args["field"]

        # Проверка наличия данных.
        if not COMPOSITIONS:
            api.abort(404, "Список произведений пуст")

        # Формирование списка числовых значений.
        values = [
            item[field] for item in COMPOSITIONS
        ]

        # Расчет статистических показателей.
        return {
            "field": field,
            "count": len(values),
            "min": min(values),
            "max": max(values),
            "avg": sum(values) / len(values)
        }
