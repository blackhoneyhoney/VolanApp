#!/usr/bin/env python
import os
import sys
import subprocess
import time


def run_command(command, check=True):
    """Выполняет команду и обрабатывает ошибки"""
    print(f"🚀 Выполняю: {command}")
    try:
        subprocess.run(command, shell=True, check=check)
    except subprocess.CalledProcessError as e:
        print(f"❌ Ошибка: {e}")
        return False
    return True


def setup_project():
    print("🎯 Настройка проекта Solversocial...")

    # Проверяем Python
    if not run_command("python --version"):
        print("❌ Python не установлен")
        return

    # Создаем виртуальное окружение
    if not os.path.exists(".venv"):
        print("📦 Создаю виртуальное окружение...")
        run_command("python -m venv .venv")

    # Активируем venv и устанавливаем зависимости
    if os.name == 'nt':  # Windows
        pip_path = ".venv\\Scripts\\pip"
        python_path = ".venv\\Scripts\\python"
    else:  # Linux/Mac
        pip_path = ".venv/bin/pip"
        python_path = ".venv/bin/python"

    print("📚 Устанавливаю зависимости...")
    run_command(f"{pip_path} install -r requirements.txt")

    # Запускаем Docker Compose
    print("🐳 Запускаю MySQL и Redis...")
    run_command("docker-compose up -d")

    # Ждем запуска MySQL
    print("⏳ Жду запуск MySQL...")
    time.sleep(10)

    # Выполняем миграции
    print("🗃️ Применяю миграции...")
    run_command(f"{python_path} manage.py makemigrations")
    run_command(f"{python_path} manage.py migrate")

    # Создаем суперпользователя
    print("👑 Создаю суперпользователя...")
    run_command(
        f'{python_path} manage.py createsuperuser --email admin@example.com --username admin',
        check=False
    )

    # Собираем статику
    print("📦 Собираю статические файлы...")
    run_command(f"{python_path} manage.py collectstatic --noinput")

    print("✅ Настройка завершена!")
    print("\n🎉 Запуск проекта:")
    print(f"   {python_path} manage.py runserver")
    print("\n📝 Доступные команды:")
    print("   docker-compose down  - остановить базы данных")
    print("   docker-compose logs  - посмотреть логи")


if __name__ == "__main__":
    setup_project()