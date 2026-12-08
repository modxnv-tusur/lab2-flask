import unittest
from copy import deepcopy
from statistics import mean

from main import app
from data import COMPOSITIONS


class TestCompositionsAPI(unittest.TestCase):
    """Тестирование API музыкальных произведений."""

    def setUp(self):
        # Сохранение исходных данных перед каждым тестом.
        self.original = deepcopy(COMPOSITIONS)
        self.client = app.test_client()
        self.url = "/api/compositions/"

        self.payload = {
            "title": "Test Composition",
            "artist": "Test Artist",
            "genre": "Rock",
            "duration": 180,
            "year": 2020,
            "bpm": 120
        }

    def tearDown(self):
        # Восстановление исходных данных после теста.
        COMPOSITIONS[:] = self.original

    def test_get_list(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), self.original)

    def test_get_item(self):
        response = self.client.get(self.url + "1")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["id"], 1)

    def test_create(self):
        response = self.client.post(self.url, json=self.payload)
        self.assertEqual(response.status_code, 201)

        new_id = response.get_json()["id"]
        response = self.client.get(self.url + str(new_id))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["title"],
                         self.payload["title"])

    def test_update(self):
        response = self.client.put(
            self.url + "1", json=self.payload
        )
        self.assertEqual(response.status_code, 200)

        response = self.client.get(self.url + "1")
        self.assertEqual(response.get_json()["duration"], 180)

    def test_delete(self):
        response = self.client.delete(self.url + "1")
        self.assertEqual(response.status_code, 204)

        response = self.client.get(self.url + "1")
        self.assertEqual(response.status_code, 404)

    def test_sorting(self):
        # Проверка всех полей в обоих направлениях.
        for field in self.original[0]:
            for order in ("asc", "desc"):
                with self.subTest(field=field, order=order):
                    response = self.client.get(
                        self.url + f"?sort={field}&order={order}"
                    )
                    expected = sorted(
                        self.original,
                        key=lambda item: item[field],
                        reverse=(order == "desc")
                    )
                    self.assertEqual(response.status_code, 200)
                    self.assertEqual(response.get_json(), expected)

    def test_statistics(self):
        # Проверка статистики по всем числовым полям.
        for field in ("id", "duration", "year", "bpm"):
            with self.subTest(field=field):
                response = self.client.get(
                    self.url + f"statistics?field={field}"
                )
                values = [x[field] for x in self.original]

                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.get_json(), {
                    "field": field,
                    "count": len(values),
                    "min": min(values),
                    "max": max(values),
                    "avg": mean(values)
                })

    def test_not_found(self):
        response = self.client.get(self.url + "999")
        self.assertEqual(response.status_code, 404)

    def test_invalid_data(self):
        self.payload["duration"] = -100
        response = self.client.post(self.url, json=self.payload)
        self.assertEqual(response.status_code, 400)
        self.assertEqual(COMPOSITIONS, self.original)

    def test_invalid_sort(self):
        response = self.client.get(self.url + "?sort=unknown")
        self.assertEqual(response.status_code, 400)

    def test_invalid_statistics(self):
        response = self.client.get(
            self.url + "statistics?field=title"
        )
        self.assertEqual(response.status_code, 400)

    def test_empty_statistics(self):
        COMPOSITIONS.clear()
        response = self.client.get(
            self.url + "statistics?field=duration"
        )
        self.assertEqual(response.status_code, 404)


if __name__ == "__main__":
    unittest.main()
