from flask_restplus import Namespace, Resource, fields

# Создание отдельного пространства имен API.
api = Namespace("part", description="some information")

# Описание модели возвращаемых данных.
info = api.model("part", {
    "id": fields.String(
        required=True,
        description="The identifier"
    ),
    "name": fields.String(
        required=True,
        description="The name"
    ),
})

# Исходный набор данных.
INFO = [
    {"id": "1111", "name": "Alex"},
]


# Получение всех записей.
@api.route("/")
class InfoList(Resource):

    @api.marshal_list_with(info)
    def get(self):
        """List all"""
        return INFO


# Получение записи по идентификатору.
@api.route("/<id>")
@api.param("id", "The identifier")
@api.response(404, "id not found")
class InfoId(Resource):

    @api.doc(params={"id": "An ID"})
    @api.marshal_with(info)
    def get(self, id):
        # Поиск записи по идентификатору.
        for idi in INFO:
            if idi["id"] == id:
                return idi

        # Демонстрационный ответ из методических указаний.
        return {"id": id, "name": "your name"}
