from pymongo import MongoClient
from datetime import datetime, timedelta
import json
import os


def archive_inactive_users():
    """Основная функция для архивации неактивных пользователей"""

    # Подключение к MongoDB
    client = MongoClient("mongodb://localhost:27017/")
    db = client["my_database"]
    collection = db["user_events"]
    archived_users = db["archived_users"]

    try:
        current_date = datetime.utcnow()
        registration_threshold = current_date - timedelta(days=30)
        activity_threshold = current_date - timedelta(days=14)

        print(f"Проверка пользователей для архивации на {current_date.strftime('%Y-%m-%d')}")

        users_to_archive = list(collection.find({
            "user_info.registration_date": {"$lt": registration_threshold},
            "event_time": {"$lt": activity_threshold}
        }))

        # Если есть пользователи для архивации
        if users_to_archive:
            # Перемещение пользователей в архивную коллекцию
            archived_ids = []
            for user in users_to_archive:
                archived_users.insert_one(user)
                archived_ids.append(user["user_id"])
                print(f"  - user_id: {user['user_id']}, email: {user['user_info']['email']}")

            # Удаление пользователей из основной коллекции
            result = collection.delete_many({"_id": {"$in": [user["_id"] for user in users_to_archive]}})

            # Формирование отчета
            report_data = {
                "archive_date": current_date.isoformat(),
                "archived_users_count": len(users_to_archive),
                "archived_users_ids": archived_ids
            }
        else:
            print("\nНет пользователей для архивации")
            report_data = {
                "archive_date": current_date.isoformat(),
                "archived_users_count": 0,
                "archived_users_ids": []
            }

        report_filename = f"{current_date.strftime('%Y-%m-%d')}.json"


        with open(report_filename, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False, default=str)
            print(f"\n✅ Отчет сохранён в файл: {report_filename}")

        return report_data

    except Exception as e:
        print(f"Возникла ошибка: {e}")
        raise


if __name__ == "__main__":
    report = archive_inactive_users()
