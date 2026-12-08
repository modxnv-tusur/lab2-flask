from flask import Blueprint, jsonify

# Создание Blueprint для отдельной части веб-сервиса.
sitepart = Blueprint(
    "sitepart",
    __name__,
    template_folder="templates",
    static_folder="static"
)


# Возвращает цветовую палитру по ее наименованию.
@sitepart.route("/colors/<palette>/")
def colors(palette):
    """Example endpoint returning a list of colors by palette
    This is using docstrings for specifications.
    ---
    parameters:
      - name: palette
        in: path
        type: string
        enum: ['all', 'rgb', 'cmyk']
        required: true
        default: all
    definitions:
      Palette:
        type: object
        properties:
          palette_name:
            type: array
            items:
              $ref: '#/definitions/Color'
      Color:
        type: string
    responses:
      200:
        description: A list of colors (may be filtered by palette)
        schema:
          $ref: '#/definitions/Palette'
        examples:
          rgb: ['red', 'green', 'blue']
    """

    # Содержимое цветовых палитр.
    all_colors = {
        "cmyk": ["cian", "magenta", "yellow", "black"],
        "rgb": ["red", "green", "blue"]
    }

    # Возвращаем все палитры или одну выбранную.
    if palette == "all":
        result = all_colors
    else:
        result = {palette: all_colors.get(palette)}

    # Преобразование словаря в JSON-ответ.
    return jsonify(result)
