from .individuals import get_queen_class
from db.database import Database

class NQueensSolver:
    def __init__(self, board_size=8, num_queens=8):
        self.board_size = board_size
        self.num_queens = num_queens
        self.solutions = []
        self.db = Database()
        self.priorities = {}
        self.fixed_positions = {}

    def set_config(self, priorities, fixed_positions):
        self.priorities = priorities
        self.fixed_positions = fixed_positions

    def solve(self):
        self.solutions.clear()
        # Создаём всех ферзей без соседей
        queens_by_col = {}
        for col in range(1, self.num_queens + 1):
            cls = get_queen_class(col)
            queen = cls(col, None, self.board_size, self.db)
            queen.priority = self.priorities.get(col, col)
            if col in self.fixed_positions:
                queen.fixed = True
                queen.fixed_row = self.fixed_positions[col]
                queen.row = queen.fixed_row
            queens_by_col[col] = queen

        # Упорядочиваем по приоритету
        sorted_queens = sorted(queens_by_col.values(), key=lambda q: q.priority)

        # Строим цепочку соседей в этом порядке
        prev = None
        for q in sorted_queens:
            q.set_neighbor(prev)
            prev = q

        # Последовательно вызываем find_solution для каждого ферзя, начиная со второго
        for i in range(1, len(sorted_queens)):
            if not sorted_queens[i].find_solution():
                return   # конфликт фиксированных или невозможность разместить

        # Сохраняем первое решение
        self._add_solution(sorted_queens)

        # Самый правый в цепочке – последний в sorted_queens
        rightmost = sorted_queens[-1]
        while rightmost.advance():
            self._add_solution(sorted_queens)

    def _add_solution(self, queens):
        positions = [(q.row, q.column) for q in queens]
        total_cost = sum(self.db.get_cell_cost(self.board_size, r, c) for r, c in positions)
        self.solutions.append((positions, total_cost))