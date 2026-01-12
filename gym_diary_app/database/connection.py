import psycopg2
from gym_diary_app.config.database import db_config


class DatabaseConnection:
    """Менеджер подключений к базе данных"""

    @staticmethod
    def create_connection():
        """
        Создает и возвращает подключение к базе данных.

        :return: Подключение к PostgreSQL
        :raises psycopg2.Error: При ошибке подключения
        """
        try:
            conn = psycopg2.connect(
                host=db_config.host,
                database=db_config.database,
                user=db_config.user,
                password=db_config.password,
                port=db_config.port
            )
            return conn
        except psycopg2.Error as e:
            print(f"Ошибка подключения к БД: {e}")
            raise

    @staticmethod
    def close_connection(connection, cursor=None):
        """
        Закрывает курсор и подключение к базе данных.

        :param connection: Объект подключения
        :param cursor: Объект курсора
        """
        try:
            if cursor:
                cursor.close()
            if connection and not connection.closed:
                connection.close()
        except Exception as e:
            print(f"Ошибка при закрытии подключения: {e}")

    @staticmethod
    def execute_query(query: str, params=None, fetch_all=False, fetch_one=False, as_dict=False):
        """
        Выполняет SQL-запрос к базе данных с поддержкой параметров и возврата данных.

        :param query: SQL-запрос
        :param params: Параметры запроса (если есть)
        :param fetch_all: Если True, возвращает все строки результата
        :param fetch_one: Если True, возвращает одну строку результата
        :param as_dict: Если True, возвращает результат в виде словарей вместо кортежей
        :return: Результат запроса (None, tuple, list или список словарей)
        :raises psycopg2.Error: При ошибке выполнения запроса
        """
        connection = DatabaseConnection.create_connection()
        cursor = connection.cursor()
        try:
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)

            if fetch_all:
                rows = cursor.fetchall()

                if as_dict and cursor.description:
                    # Получаем имена колонок
                    column_names = [desc[0] for desc in cursor.description]
                    # Преобразуем в список словарей
                    return [dict(zip(column_names, row)) for row in rows]
                else:
                    # Возвращаем как есть (кортежи)
                    if rows and len(rows[0]) == 1:
                        return [row[0] for row in rows]
                    return rows

            elif fetch_one:
                row = cursor.fetchone()

                if as_dict and cursor.description and row:
                    column_names = [desc[0] for desc in cursor.description]
                    return dict(zip(column_names, row))
                else:
                    return row
            else:
                connection.commit()
                return None

        except psycopg2.Error as e:
            print(f"Ошибка при выполнении запроса к БД: {e}")
            raise
        finally:
            DatabaseConnection.close_connection(connection, cursor)
