from services import film_service, schedule_service, cinema_service, auth, export_service


def _print_schedules(schedules, empty_message="Сеансов пока нет."):
    if not schedules:
        print(empty_message)
        return
    for s in schedules:
        link_info = f" | Ссылка: {s.cinema_link}" if s.cinema_link else ""
        print(f"{s.date_time} | Фильм: {s.film_name} | Зал: {s.cinema_name}{link_info}")


def _choose_film(films=None, show_list=True):

    if films is None:
        films = film_service.get_all_films()
    if not films:
        print("Фильмов пока нет.")
        return None
    if show_list:
        print("\n--- Выберите фильм ---")
        for i, f in enumerate(films, start=1):
            print(f"{i}. {f.film_name} (ID: {f.film_id}) | {f.film_time} мин.")
    raw = input("Введите номер фильма из списка (0 - отмена): ").strip()
    try:
        number = int(raw)
    except ValueError:
        print("[ОШИБКА] Нужно ввести номер фильма числом.")
        return None
    if number == 0:
        return None
    if not 1 <= number <= len(films):
        print("[ОШИБКА] Нет фильма с таким номером в списке.")
        return None
    return films[number - 1]


def _choose_cinema():

    cinemas = cinema_service.get_all_cinemas()
    if not cinemas:
        print("Кинотеатров пока нет.")
        return None
    print("\n--- Выберите кинотеатр ---")
    for i, c in enumerate(cinemas, start=1):
        link_info = f" | {c.link}" if c.link else ""
        print(f"{i}. {c.cinemaname} (ID: {c.cinema_id}){link_info}")
    raw = input("Введите номер кинотеатра из списка (0 - отмена): ").strip()
    try:
        number = int(raw)
    except ValueError:
        print("[ОШИБКА] Нужно ввести номер кинотеатра числом.")
        return None
    if number == 0:
        return None
    if not 1 <= number <= len(cinemas):
        print("[ОШИБКА] Нет кинотеатра с таким номером в списке.")
        return None
    return cinemas[number - 1]


def _show_schedules_by_film(film):
    try:
        schedules = schedule_service.get_schedules_by_film(film.film_id)
    except Exception as e:
        print(f"[ОШИБКА] {e}")
        return
    print(f"\n--- Сеансы фильма «{film.film_name}» ---")
    _print_schedules(schedules, empty_message=f"Сеансов фильма «{film.film_name}» пока нет.")


def _show_schedules_by_cinema(cinema):
    try:
        schedules = schedule_service.get_schedules_by_cinema(cinema.cinema_id)
    except Exception as e:
        print(f"[ОШИБКА] {e}")
        return
    print(f"\n--- Сеансы кинотеатра «{cinema.cinemaname}» ---")
    _print_schedules(schedules, empty_message=f"Сеансов кинотеатра «{cinema.cinemaname}» пока нет.")


def _view_schedules_submenu():
    while True:
        print("\n--- Просмотр сеансов ---")
        print("1. Все сеансы (по умолчанию)")
        print("2. Сортировать по дате (возрастание)")
        print("3. Сортировать по дате (убывание)")
        print("4. Сортировать по кинотеатру (А-Я)")
        print("5. Сортировать по кинотеатру (Я-А)")
        print("6. Сортировать по фильму (А-Я)")
        print("7. Сортировать по фильму (Я-А)")
        print("8. Поиск фильмов по первой букве")
        print("9. Выбрать фильм и показать его сеансы")
        print("10. Выбрать кинотеатр и показать его сеансы")
        print("0. Назад")
        choice = input("Выберите действие: ")

        if choice == "1":
            schedules = schedule_service.get_all_schedules()
            print("\n--- Расписание сеансов ---")
            _print_schedules(schedules)

        elif choice == "2":
            schedules = schedule_service.get_schedules_sorted_by_date(asc=True)
            print("\n--- Расписание сеансов (по дате ↑) ---")
            _print_schedules(schedules)

        elif choice == "3":
            schedules = schedule_service.get_schedules_sorted_by_date(asc=False)
            print("\n--- Расписание сеансов (по дате ↓) ---")
            _print_schedules(schedules)

        elif choice == "4":
            schedules = schedule_service.get_schedules_sorted_by_cinema(asc=True)
            print("\n--- Расписание сеансов (по кинотеатру А-Я) ---")
            _print_schedules(schedules)

        elif choice == "5":
            schedules = schedule_service.get_schedules_sorted_by_cinema(asc=False)
            print("\n--- Расписание сеансов (по кинотеатру Я-А) ---")
            _print_schedules(schedules)

        elif choice == "6":
            schedules = schedule_service.get_schedules_sorted_by_film(asc=True)
            print("\n--- Расписание сеансов (по фильму А-Я) ---")
            _print_schedules(schedules)

        elif choice == "7":
            schedules = schedule_service.get_schedules_sorted_by_film(asc=False)
            print("\n--- Расписание сеансов (по фильму Я-А) ---")
            _print_schedules(schedules)

        elif choice == "8":
            letter = input("Введите первую букву названия фильма: ").strip()
            if len(letter) != 1:
                print("Пожалуйста, введите только одну букву.")
                continue
            try:
                films = film_service.get_films_by_first_letter(letter)
                if not films:
                    print(f"Фильмов на букву '{letter.upper()}' не найдено.")
                else:
                    print(f"\n--- Фильмы на букву '{letter.upper()}' ---")
                    for i, f in enumerate(films, start=1):
                        print(f"{i}. {f.film_name} (ID: {f.film_id}) | {f.film_time} мин.")
                    film = _choose_film(films, show_list=False)
                    if film:
                        _show_schedules_by_film(film)
            except Exception as e:
                print(f"[ОШИБКА] {e}")

        elif choice == "9":
            film = _choose_film()
            if film:
                _show_schedules_by_film(film)

        elif choice == "10":
            cinema = _choose_cinema()
            if cinema:
                _show_schedules_by_cinema(cinema)

        elif choice == "0":
            break
        else:
            print("Неверный пункт меню.")


def admin_menu(user):
    while True:
        print(f"\n===== МЕНЮ АДМИНИСТРАТОРА ({user.username}) =====")
        print("1. Добавить фильм")
        print("2. Посмотреть все фильмы")
        print("3. Добавить сеанс в расписание")
        print("4. Посмотреть все сеансы")
        if user.userrole_id == 1:
            print("5. Зарегистрировать администратора кинотеатра")
            print("6. Экспортировать расписание (JSON, CSV, XML, YAML)")
        print("0. Выйти из аккаунта")
        choice = input("Выберите действие: ")

        if choice == "1":
            film_name = input("Название фильма: ")
            film_descr = input("Описание (можно пропустить): ")
            try:
                film_time = int(input("Длительность в минутах: "))
                film_service.create_film(film_name, film_descr, film_time, user.userrole_id)
                print("Фильм успешно добавлен!")
            except ValueError:
                print("[ОШИБКА] Длительность должна быть числом.")
            except Exception as e:
                print(f"[ОШИБКА] {e}")

        elif choice == "2":
            films = film_service.get_all_films()
            print("\n--- Список фильмов ---")
            for f in films:
                print(f"ID: {f.film_id} | {f.film_name} | {f.film_time} мин.")

        elif choice == "3":
            if user.userrole_id == 2:
                print("\n(Кинотеатр выбирается автоматически — ваш прикреплённый кинотеатр)")
            else:
                print("\n(Подсказка: сначала посмотрите ID фильмов и кинотеатров)")
            try:
                film_id = int(input("ID фильма: "))
                if user.userrole_id == 2:
                    # Администратор кинотеатра добавляет сеансы только в свой кинотеатр.
                    if not user.cinema_id:
                        raise Exception("Вы не прикреплены ни к одному кинотеатру. Обратитесь к системному администратору.")
                    cinema_id = user.cinema_id
                    own_cinema = cinema_service.get_cinema_by_id(cinema_id)
                    cinema_label = own_cinema.cinemaname if own_cinema else f"ID {cinema_id}"
                    print(f"Кинотеатр: {cinema_label}")
                else:
                    cinema_id = int(input("ID кинотеатра: "))
                date_str = input("Дата и время (ГГГГ-ММ-ДД ЧЧ:ММ): ").strip()

                import datetime
                date_time = datetime.datetime.strptime(date_str, "%Y-%m-%d %H:%M")

                schedule_service.create_schedule(date_time, film_id, cinema_id, user.user_id, user.userrole_id)
                print("Сеанс успешно добавлен в расписание!")
            except ValueError as e:
                print(f"[ОШИБКА] Неверный формат ввода числа или даты: {e}")
            except Exception as e:
                print(f"[ОШИБКА] {e}")

        elif choice == "4":
            _view_schedules_submenu()

        elif choice == "5" and user.userrole_id == 1:
            print("\n--- Регистрация администратора кинотеатра ---")
            username = input("Имя администратора: ")
            login_value = input("Логин: ")
            password_value = input("Пароль: ")
            cinema = _choose_cinema()
            if not cinema:
                print("\nРегистрация отменена: кинотеатр не выбран.")
            else:
                try:
                    auth.register_cinema_admin(username, login_value, password_value, cinema.cinema_id)
                    print(f"\nАдминистратор кинотеатра «{cinema.cinemaname}» успешно зарегистрирован!")
                except Exception as e:
                    print(f"\n[ОШИБКА] {e}")

        elif choice == "6" and user.userrole_id == 1:
            try:
                export_service.export_all()
            except Exception as e:
                print(f"\n[ОШИБКА] {e}")

        elif choice == "0":
            print("Выход из аккаунта...")
            break
        else:
            print("Неверный пункт меню.")


def client_menu(user):
    while True:
        print(f"\n===== МЕНЮ КЛИЕНТА ({user.username}) =====")
        print("1. Посмотреть расписание сеансов")
        print("0. Выйти из аккаунта")
        choice = input("Выберите действие: ")

        if choice == "1":
            _view_schedules_submenu()

        elif choice == "0":
            print("Выход из аккаунта...")
            break
        else:
            print("Неверный пункт меню.")