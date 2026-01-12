import unittest
from unittest.mock import patch, MagicMock
from gym_diary_app.models import WorkoutSet
from gym_diary_app.database.repository.exircise_repository import ExerciseRepository
from gym_diary_app.database.connection import DatabaseConnection


class TestDatabaseConnection(unittest.TestCase):

    @patch("gym_diary_app.database.connection.psycopg2.connect")
    def test_create_connection_success(self, mock_connect):
        """Проверка успешного создания подключения"""
        mock_conn = MagicMock()
        mock_connect.return_value = mock_conn

        conn = DatabaseConnection.create_connection()
        self.assertEqual(conn, mock_conn)
        mock_connect.assert_called_once()


class TestExerciseRepository(unittest.TestCase):

    @patch.object(DatabaseConnection, "execute_query")
    def test_select_workout_sets(self, mock_execute):
        """Проверка получения списка WorkoutSet"""
        mock_execute.return_value = [
            {
                "id": 1,
                "workout_date": "2026-01-01",
                "exercise_name": "Жим лежа",
                "set_num": 1,
                "weight": 100,
                "reps": 10,
                "notes": "Отказ мышц"
            }
        ]

        result = ExerciseRepository.select_workout_sets()
        self.assertIsInstance(result, list)
        self.assertEqual(len(result), 1)

        ws = result[0]
        self.assertIsInstance(ws, WorkoutSet)
        self.assertEqual(ws.exercise_name, "Жим лежа")
        self.assertEqual(ws.notes, "Отказ мышц")
        self.assertEqual(ws.set_num, 1)
        self.assertEqual(ws.weight, 100)
        self.assertEqual(ws.reps, 10)
        self.assertEqual(ws.date, "2026-01-01")

    @patch.object(DatabaseConnection, "execute_query")
    def test_insert_workout_set_success(self, mock_execute):
        """Проверка успешного добавления WorkoutSet"""
        ws = WorkoutSet(date="2026-01-01", exercise_name="Жим лежа", set_num=1, weight=100, reps=10)

        mock_execute.side_effect = [(1,), None]

        ExerciseRepository.insert_workout_set(ws)

        self.assertEqual(mock_execute.call_count, 2)
        self.assertIn("select id from exercises", mock_execute.call_args_list[0][0][0])
        self.assertIn("INSERT INTO gym_log", mock_execute.call_args_list[1][0][0])

    @patch.object(DatabaseConnection, "execute_query")
    def test_insert_workout_set_exercise_not_found(self, mock_execute):
        """Проверка исключения, если упражнение не найдено"""
        ws = WorkoutSet(date="2026-01-01", exercise_name="Test", set_num=1, weight=100, reps=10)
        mock_execute.return_value = None

        with self.assertRaises(ValueError) as context:
            ExerciseRepository.insert_workout_set(ws)
        self.assertIn("не найдено в базе", str(context.exception))


if __name__ == "__main__":
    unittest.main()
