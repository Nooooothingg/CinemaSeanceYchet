PRAGMA foreign_keys = ON;


DROP TABLE IF EXISTS Schedule;
DROP TABLE IF EXISTS Users;
DROP TABLE IF EXISTS Cinema;
DROP TABLE IF EXISTS Film;
DROP TABLE IF EXISTS UserRole;

CREATE TABLE UserRole (
    UserRole_ID  INTEGER PRIMARY KEY AUTOINCREMENT,
    name         TEXT NOT NULL UNIQUE,
    description  TEXT
);

INSERT INTO UserRole (name)
VALUES
    ('sysadmin'),
    ('cinema_admin'),
    ('buyer');

CREATE TABLE Cinema (
    Cinema_ID    INTEGER PRIMARY KEY AUTOINCREMENT,
    name         TEXT NOT NULL,
    description  TEXT,
    link         TEXT
);


INSERT INTO Cinema (name, description, link)
VALUES
    ('Киноконцерн "Мир"', 'Крупный мультиплекс в центре Нижнего Новгорода', 'https://kinomir.ru/nizhny-novgorod'),
    ('Киноклуб "Октябрь"', 'Исторический кинотеатр с атмосферой ретро', 'https://oktyabr-cinema.ru'),
    ('Синема Парк "Фантастика"', 'Современный кинотеатр в ТРЦ "Фантастика"', 'https://cinemapark.ru/nizhny-novgorod/fantastika'),
    ('Киноклуб "Родина"', 'Уютный кинотеатр в Советском районе', 'https://rodina-cinema.ru'),
    ('IMAX "Премьера"', 'Кинотеатр с IMAX экраном в ТРЦ "Премьера"', 'https://imax-premiera.ru');

-- Cinema_ID: кинотеатр, к которому прикреплён администратор кинотеатра (роль 2).
-- У одного кинотеатра может быть несколько администраторов (нет UNIQUE на Cinema_ID),
-- а у системного администратора (роль 1) и покупателя (роль 3) Cinema_ID не заполняется.
CREATE TABLE Users (
    User_ID       INTEGER PRIMARY KEY AUTOINCREMENT,
    UserRole_ID   INTEGER NOT NULL,
    username     TEXT NOT NULL,
    login         TEXT NOT NULL UNIQUE,
    passwordHash  TEXT NOT NULL,
    Cinema_ID     INTEGER,
    FOREIGN KEY (UserRole_ID) REFERENCES UserRole(UserRole_ID)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,
    FOREIGN KEY (Cinema_ID) REFERENCES Cinema(Cinema_ID)
        ON UPDATE CASCADE
        ON DELETE SET NULL,
    CHECK (UserRole_ID != 2 OR Cinema_ID IS NOT NULL)
);


INSERT INTO Users (UserRole_ID, username, login, passwordHash, Cinema_ID)
VALUES
    (1, 'Administrator', 'admin',       'f730b607f702ba1ebc5eee461f9af7f6$70e123f058ac1dc2baba82b839a38b727a43febe3261081a05927a2d6e680b9b', NULL),
    (2, 'Dana',          'cin_admin',   'hash2', 1),
    (3, 'Alexander',     'Pistoletov',  'hash3', NULL);

CREATE TABLE Film (
    Film_ID INTEGER PRIMARY KEY AUTOINCREMENT,
    Film_name TEXT NOT NULL,
    Film_descr TEXT,
    Film_time INTEGER NOT NULL
);
INSERT INTO Film (Film_name, Film_descr, Film_time)
VALUES
    ('Бесславные ублюдки', 'Хороший фильм, добрый, поучительный', 153),
    ('Интерстеллар', 'Эпическое космическое приключение о поиске нового дома для человечества', 169),
    ('Начало', 'Триллер о ворах, проникающих в сны людей', 148),
    ('Матрица', 'Классика киберпанка о виртуальной реальности', 136),
    ('Побег из Шоушенка', 'История надежды и дружбы в тюремных стенах', 142),
    ('Форрест Гамп', 'Жизненный путь простого человека с большим сердцем', 142),
    ('Зеленая миля', 'Мистическая драма о тюремном блоке смертников', 189),
    ('Список Шиндлера', 'История спасения жизней во время Холокоста', 195);

CREATE TABLE Schedule (
    Schedule_ID  INTEGER PRIMARY KEY AUTOINCREMENT,
    date_time DATETIME NOT NULL,
    Film_ID    INTEGER NOT NULL,
    Cinema_ID    INTEGER NOT NULL,
    admin_ID     INTEGER NOT NULL,
    FOREIGN KEY (Cinema_ID) REFERENCES Cinema(Cinema_ID)
        ON UPDATE CASCADE
        ON DELETE CASCADE,
    FOREIGN KEY (admin_ID) REFERENCES Users(User_ID)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,
    FOREIGN KEY (Film_ID) REFERENCES Film(Film_ID)
        ON UPDATE CASCADE
        ON DELETE CASCADE
);
INSERT INTO Schedule (date_time, Film_ID, Cinema_ID, admin_ID)
VALUES
    ('2026-10-15 14:30:00', 1, 1, 2),
    -- 15 декабря 2026
    ('2026-12-15 10:00:00', 2, 1, 2),
    ('2026-12-15 13:00:00', 3, 1, 2),
    ('2026-12-15 16:00:00', 4, 1, 2),
    ('2026-12-15 19:00:00', 5, 1, 2),
    ('2026-12-15 10:30:00', 2, 2, 2),
    ('2026-12-15 13:30:00', 6, 2, 2),
    ('2026-12-15 16:30:00', 7, 2, 2),
    ('2026-12-15 19:30:00', 8, 2, 2),
    ('2026-12-15 11:00:00', 3, 3, 2),
    ('2026-12-15 14:00:00', 4, 3, 2),
    ('2026-12-15 17:00:00', 5, 3, 2),
    ('2026-12-15 20:00:00', 1, 3, 2),
    ('2026-12-15 10:00:00', 6, 4, 2),
    ('2026-12-15 13:00:00', 7, 4, 2),
    ('2026-12-15 16:00:00', 8, 4, 2),
    ('2026-12-15 19:00:00', 2, 4, 2),
    ('2026-12-15 11:00:00', 4, 5, 2),
    ('2026-12-15 14:00:00', 5, 5, 2),
    ('2026-12-15 17:00:00', 1, 5, 2),
    ('2026-12-15 20:00:00', 3, 5, 2),
    -- 16 декабря 2026
    ('2026-12-16 10:00:00', 5, 1, 2),
    ('2026-12-16 13:00:00', 6, 1, 2),
    ('2026-12-16 16:00:00', 7, 1, 2),
    ('2026-12-16 19:00:00', 8, 1, 2),
    ('2026-12-16 10:30:00', 1, 2, 2),
    ('2026-12-16 13:30:00', 2, 2, 2),
    ('2026-12-16 16:30:00', 3, 2, 2),
    ('2026-12-16 19:30:00', 4, 2, 2),
    ('2026-12-16 11:00:00', 6, 3, 2),
    ('2026-12-16 14:00:00', 7, 3, 2),
    ('2026-12-16 17:00:00', 8, 3, 2),
    ('2026-12-16 20:00:00', 1, 3, 2),
    ('2026-12-16 10:00:00', 3, 4, 2),
    ('2026-12-16 13:00:00', 4, 4, 2),
    ('2026-12-16 16:00:00', 5, 4, 2),
    ('2026-12-16 19:00:00', 6, 4, 2),
    ('2026-12-16 11:00:00', 7, 5, 2),
    ('2026-12-16 14:00:00', 8, 5, 2),
    ('2026-12-16 17:00:00', 1, 5, 2),
    ('2026-12-16 20:00:00', 2, 5, 2);
