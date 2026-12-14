from repositories import schedule_rep, film_rep, cinema_rep, users_rep
import datetime
import threading
import time

_cleanup_thread: threading.Thread | None = None


def create_schedule(date_time: datetime.datetime, film_id: int, cinema_id: int, admin_id: int, user_role_id: int):
    # 1. Проверка прав (системный администратор или администратор кинотеатра)
    if user_role_id not in (1, 2):
        raise Exception("Только администратор может создавать сеансы")

    # 1.1. Администратор кинотеатра (роль 2) может добавлять сеансы только
    # в свой прикреплённый кинотеатр. Системный администратор (роль 1) — в любой.
    if user_role_id == 2:
        admin = users_rep.get_by_id(admin_id)
        if not admin or admin.cinema_id is None:
            raise Exception("Администратор кинотеатра не прикреплён ни к одному кинотеатру")
        if admin.cinema_id != cinema_id:
            raise Exception("Администратор кинотеатра может добавлять сеансы только в свой кинотеатр")

    # 2. Проверка существования фильма
    film = film_rep.get_by_id(film_id)
    if not film:
        raise Exception("Фильм с таким ID не найден")

    # 3. Проверка существования кинотеатра
    if not cinema_rep.get_by_id(cinema_id):
        raise Exception("Кинотеатр с таким ID не найден")

    # 4. Проверка даты (нельзя создать сеанс в прошлом)
    if date_time < datetime.datetime.now():
        raise Exception("Нельзя создать сеанс в прошлом")

    # 5. Проверка наложения сеансов в одном кинотеатре
    new_end = date_time + datetime.timedelta(minutes=int(film.film_time))
    existing_schedules = schedule_rep.get_by_cinema(cinema_id)
    for existing in existing_schedules:
        existing_end = existing.date_time + datetime.timedelta(minutes=int(existing.film_time or 0))
        if date_time < existing_end and new_end > existing.date_time:
            raise Exception(
                f"Сеанс накладывается на существующий: {existing.date_time} - {existing_end} "
                f"(фильм: {existing.film_name})"
            )

    # Если все проверки пройдены - создаем
    schedule_rep.create(date_time, film_id, cinema_id, admin_id)


def cleanup_expired_schedules(now: datetime.datetime | None = None) -> int:
    """Удаляет сеансы, которые уже закончились. Возвращает число удалённых."""
    return schedule_rep.delete_expired(now)


def start_expired_cleanup_thread(interval_seconds: int = 60) -> threading.Thread:
    """Запускает фоновую проверку: завершённые сеансы удаляются сами,
    даже если пользователь просто находится в меню. Повторный запуск игнорируется."""
    global _cleanup_thread
    if _cleanup_thread is not None and _cleanup_thread.is_alive():
        return _cleanup_thread

    def _loop():
        while True:
            try:
                cleanup_expired_schedules()
            except Exception:
                pass
            time.sleep(interval_seconds)

    _cleanup_thread = threading.Thread(
        target=_loop, name="expired-schedules-cleanup", daemon=True
    )
    _cleanup_thread.start()
    return _cleanup_thread


def get_all_schedules():
    cleanup_expired_schedules()
    return schedule_rep.get_all()


def get_schedules_sorted_by_date(asc: bool = True):
    cleanup_expired_schedules()
    return schedule_rep.get_all_sorted_by_date(asc)


def get_schedules_sorted_by_cinema(asc: bool = True):
    cleanup_expired_schedules()
    return schedule_rep.get_all_sorted_by_cinema(asc)


def get_schedules_sorted_by_film(asc: bool = True):
    cleanup_expired_schedules()
    return schedule_rep.get_all_sorted_by_film(asc)


def get_schedules_by_film(film_id: int):
    cleanup_expired_schedules()
    if not film_rep.get_by_id(film_id):
        raise Exception("Фильм с таким ID не найден")
    return schedule_rep.get_by_film(film_id)


def get_schedules_by_cinema(cinema_id: int):
    cleanup_expired_schedules()
    if not cinema_rep.get_by_id(cinema_id):
        raise Exception("Кинотеатр с таким ID не найден")
    return schedule_rep.get_by_cinema(cinema_id)