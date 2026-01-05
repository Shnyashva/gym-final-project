class WorkoutSet:
    def __init__(self, date, exercise_name: str,
                 set_num: int, weight: float, reps: int,
                 record_id: str = None, notes: str = None):
        """
        Инициализация объекта записи подхода упражнения
        """
        if record_id is not None:
            self.id = record_id
        self.date = date
        self.exercise_name = exercise_name
        self.set_num = set_num
        self.weight = weight
        self.reps = reps
        self.notes = notes if notes is not None else ""

    def to_dict(self):
        """
        Преобразует объект WorkoutSet в словарь.

        Returns:
            dict: Словарь с данными упражнения
        """
        data = {
            'date': self.date,
            'exercise_name': self.exercise_name,
            'set_num': self.set_num,
            'weight': self.weight,
            'reps': self.reps,
            'notes': self.notes if self.notes is not None else ""
        }

        return data
