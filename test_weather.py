import unittest
import os
import json
import tempfile
from weather_logic import WeatherRecord, WeatherStorage


class TestWeatherRecord(unittest.TestCase):

    def test_valid_creation(self):
        record = WeatherRecord("2026-04-26", 22.5, "Солнечно", False)
        self.assertEqual(record.date, "2026-04-26")
        self.assertEqual(record.temperature, 22.5)
        self.assertEqual(record.description, "Солнечно")
        self.assertFalse(record.precipitation)

    def test_validate_correct_data(self):
        error = WeatherRecord.validate("2026-04-26", "22.5", "Солнечно", False)
        self.assertIsNone(error)

    def test_validate_negative_temperature(self):
        error = WeatherRecord.validate("2026-04-26", "-15.5", "Морозно", False)
        self.assertIsNone(error)

    def test_validate_zero_temperature(self):
        error = WeatherRecord.validate("2026-04-26", "0", "Ноль", False)
        self.assertIsNone(error)

    def test_validate_wrong_date_format(self):
        error = WeatherRecord.validate("31.12.2026", "22.5", "Солнечно", False)
        self.assertIsNotNone(error)
        self.assertIn("формате", error)

    def test_validate_invalid_temperature_not_number(self):
        error = WeatherRecord.validate("2026-04-26", "очень тепло", "Солнечно", False)
        self.assertIsNotNone(error)
        self.assertIn("числом", error)

    def test_validate_empty_description(self):
        error = WeatherRecord.validate("2026-04-26", "22.5", "", False)
        self.assertIsNotNone(error)
        self.assertIn("пустым", error)

    def test_validate_description_only_spaces(self):
        error = WeatherRecord.validate("2026-04-26", "22.5", "   ", False)
        self.assertIsNotNone(error)

    def test_validate_empty_date(self):
        error = WeatherRecord.validate("", "22.5", "Солнечно", False)
        self.assertIsNotNone(error)

    def test_validate_empty_temperature(self):
        error = WeatherRecord.validate("2026-04-26", "", "Солнечно", False)
        self.assertIsNotNone(error)

    def test_validate_extreme_low_temperature(self):
        error = WeatherRecord.validate("2026-04-26", "-100", "Очень холодно", False)
        self.assertIsNone(error)

    def test_validate_extreme_low_temperature_below_limit(self):
        error = WeatherRecord.validate("2026-04-26", "-101", "Слишком холодно", False)
        self.assertIsNotNone(error)

    def test_validate_extreme_high_temperature(self):
        error = WeatherRecord.validate("2026-04-26", "100", "Очень жарко", False)
        self.assertIsNone(error)

    def test_validate_extreme_high_temperature_above_limit(self):
        error = WeatherRecord.validate("2026-04-26", "101", "Слишком жарко", False)
        self.assertIsNotNone(error)

    def test_validate_february_29_leap_year(self):
        error = WeatherRecord.validate("2024-02-29", "0", "Високосный год", False)
        self.assertIsNone(error)

    def test_validate_february_29_not_leap_year(self):
        error = WeatherRecord.validate("2023-02-29", "0", "Не существует", False)
        self.assertIsNotNone(error)

    def test_to_dict_and_from_dict(self):
        original = WeatherRecord("2026-04-26", 18.0, "Облачно", True)
        dict_data = original.to_dict()
        restored = WeatherRecord.from_dict(dict_data)

        self.assertEqual(original.date, restored.date)
        self.assertEqual(original.temperature, restored.temperature)
        self.assertEqual(original.description, restored.description)
        self.assertEqual(original.precipitation, restored.precipitation)


class TestWeatherStorage(unittest.TestCase):

    def setUp(self):
        self.temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.json')
        self.temp_file.close()
        self.storage = WeatherStorage(self.temp_file.name)

    def tearDown(self):
        if os.path.exists(self.temp_file.name):
            os.unlink(self.temp_file.name)

    def test_save_and_load(self):
        records = [
            WeatherRecord("2026-04-26", 20.0, "Солнечно", False),
            WeatherRecord("2026-04-27", 15.5, "Дождь", True)
        ]

        self.storage.save(records)
        loaded = self.storage.load()

        self.assertEqual(len(loaded), 2)
        self.assertEqual(loaded[0].date, "2026-04-26")
        self.assertEqual(loaded[0].temperature, 20.0)
        self.assertEqual(loaded[1].description, "Дождь")
        self.assertEqual(loaded[1].precipitation, True)

    def test_save_empty_list(self):
        self.storage.save([])
        loaded = self.storage.load()
        self.assertEqual(loaded, [])

    def test_load_nonexistent_file(self):
        storage = WeatherStorage("nonexistent_file_12345.json")
        records = storage.load()
        self.assertEqual(records, [])


class TestIntegration(unittest.TestCase):

    def test_full_cycle(self):
        original_records = [
            WeatherRecord("2026-04-26", 22.5, "Солнечно", False),
            WeatherRecord("2026-04-27", 18.0, "Облачно", True)
        ]

        with tempfile.NamedTemporaryFile(delete=False, suffix='.json') as f:
            temp_filename = f.name
        storage = WeatherStorage(temp_filename)
        storage.save(original_records)

        loaded_records = storage.load()

        self.assertEqual(len(loaded_records), 2)
        self.assertEqual(loaded_records[0].date, original_records[0].date)
        self.assertEqual(loaded_records[0].temperature, original_records[0].temperature)
        self.assertEqual(loaded_records[1].precipitation, original_records[1].precipitation)

        os.unlink(temp_filename)

    def test_validation_before_save(self):
        error = WeatherRecord.validate("2026-04-26", "не число", "Описание", False)
        self.assertIsNotNone(error)


if __name__ == "__main__":
    unittest.main()