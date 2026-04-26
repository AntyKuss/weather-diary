import json
import os
from datetime import datetime
from typing import List, Optional

class WeatherRecord:
    def __init__(self, date: str, temperature: float, description: str, precipitation: bool):
        self.date = date
        self.temperature = temperature
        self.description = description
        self.precipitation = precipitation

    def to_dict(self) -> dict:
        return {
            "date": self.date,
            "temperature": self.temperature,
            "description": self.description,
            "precipitation": self.precipitation
        }
    @staticmethod
    def from_dict(data: dict):
        return  WeatherRecord(
            data["date"],
            data["temperature"],
            data["description"],
            data["precipitation"]
        )

    @staticmethod
    def validate(date: str, temperature: str, description: str, precipitation: bool) -> Optional[str]:
        try:
            datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            return "Дата должна быть в формате ГГГГ-ММ-ДД (например, 2026-12-31)"

        try:
            temp_float = float(temperature)
            if temp_float < -100 or temp_float > 100:
                return "Температура должна быть в разумных пределах (-100°C до +100°C)"
        except ValueError:
            return "Температура должна быть числом (например, 15.5 или -5)"

        if not description or not description.strip():
            return "Описание погоды не может быть пустым"

        return None

class WeatherStorage:
    def __init__(self, filename: str = "weather.json"):
        self.filename = filename

    def save(self, records: List[WeatherRecord]) -> None:
        data = [record.to_dict() for record in records]
        with open(self.filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, ensure_ascii=False)

    def load(self) -> List[WeatherRecord]:
        if not os.path.exists(self.filename):
            return []

        with open(self.filename, 'r', encoding='utf-8') as f:
            data = json.load(f)

        return [WeatherRecord.from_dict(item) for item in data]