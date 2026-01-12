from gym_diary_app.database.connection import DatabaseConnection
from gym_diary_app.models import WorkoutSet


class ExerciseRepository:
    """Репозиторий для работы с упражнениями и подходами в базе данных"""

    @staticmethod
    def select_workout_sets() -> list[WorkoutSet]:
        """
        Получает список всех подходов из дневника тренировок.

        :return: Список объектов WorkoutSet
        """
        query = """
        SELECT 
            gl.id,
            gl.workout_date,
            gl.set_num,
            gl.weight,
            gl.reps,
            gl.notes,
            e.name AS exercise_name
        FROM gym_log gl
        JOIN exercises e ON gl.exercise_id = e.id
        ORDER BY 
            gl.workout_date DESC,
            e.name ASC,
            gl.set_num ASC;
        """
        results = DatabaseConnection.execute_query(
            query,
            fetch_all=True,
            as_dict=True
        )

        if not results:
            return []

        workout_sets = []
        for row in results:
            workout_set = WorkoutSet(
                date=row['workout_date'],
                exercise_name=row['exercise_name'],
                set_num=row['set_num'],
                weight=row['weight'],
                reps=row['reps'],
                record_id=row['id'],
                notes=row.get('notes')
            )
            workout_sets.append(workout_set)

        return workout_sets

    @staticmethod
    def insert_workout_set(workout_set: WorkoutSet):
        """
        Добавляет новый подход в дневник тренировок.

        :param workout_set: Объект WorkoutSet для добавления
        :raises ValueError: Если упражнение не найдено в базе
        """
        ex_id = DatabaseConnection.execute_query("select id from exercises where name = %s",
                                                 params=(workout_set.exercise_name,),
                                                 fetch_one=True)
        if ex_id:
            exercise_id = ex_id[0]
        else:
            raise ValueError(f"Упражнение '{workout_set.exercise_name}' не найдено в базе")
        DatabaseConnection.execute_query(
            """
            INSERT INTO gym_log (workout_date, exercise_id, set_num, weight, reps, notes)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            params=(
                workout_set.date,
                exercise_id,
                workout_set.set_num,
                workout_set.weight,
                workout_set.reps,
                workout_set.notes if workout_set.notes else None
            )
        )

    @staticmethod
    def delete_workout_set(workout_set_id: int):
        """
        Удаляет подход из дневника по его идентификатору.

        :param workout_set_id: ID подхода
        """
        DatabaseConnection.execute_query("delete from gym_log where id = %s",
                                         params=(workout_set_id,))

    @staticmethod
    def select_muscle_groups():
        """
        Получает список всех групп мышц из базы.

        :return: Список названий групп мышц
        """
        return DatabaseConnection.execute_query("select name from muscle_groups order by id", fetch_all=True)

    @staticmethod
    def select_exercises_by_muscle_group(muscle_group):
        """
        Получает список упражнений для указанной группы мышц.

        :param muscle_group: Название группы мышц
        :return: Список названий упражнений
        """
        return DatabaseConnection.execute_query(
            """
            select e.\"name\" from exercises e 
            join muscle_groups mg on mg.id = e.muscle_group_id 
            where mg.name = %s
            """,
            params=(muscle_group,),
            fetch_all=True)
