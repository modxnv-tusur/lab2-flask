from flask import Flask
from flask_restplus import Api

from compositions import api as compositions_api

# Создание приложения Flask.
app = Flask(__name__)

# Инициализация REST API и документации Swagger.
api = Api(
    app,
    version="1.0",
    title="Музыкальные произведения",
    description="Лабораторная работа № 2. Вариант 10.",
    prefix="/api",
    doc="/docs/"
)

# Подключение пространства имен музыкальных произведений.
api.add_namespace(compositions_api)


# Запуск приложения в режиме отладки.
if __name__ == "__main__":
    app.run(debug=True)
