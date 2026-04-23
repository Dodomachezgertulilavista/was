import sys
import unittest
from unittest.mock import patch

class GameModel:
    def __init__(self):
        self.board = self._create_board()
        self.turn = 'S'
        self.winner = None

    def _create_board(self):
        board = [['.' if (r + c) % 2 != 0 else ' ' for c in range(8)] for r in range(8)]
        board[0][1], board[0][3], board[0][5], board[0][7] = '1', '2', '3', '4'
        board[7][0] = 'S'
        return board

    def get_piece_pos(self, char):
        for r in range(8):
            for c in range(8):
                if self.board[r][c] == char:
                    return (r, c)
        return None

    def get_all_possible_moves(self):
        moves = []
        if self.turn == 'S':
            pos = self.get_piece_pos('S')
            if pos:
                dirs = [(-1, -1, "Вверх-Влево"), (-1, 1, "Вверх-Вправо"), 
                        (1, -1, "Вниз-Влево"), (1, 1, "Вниз-Вправо")]
                for dr, dc, desc in dirs:
                    nr, nc = pos[0] + dr, pos[1] + dc
                    if 0 <= nr < 8 and 0 <= nc < 8 and self.board[nr][nc] == '.':
                        moves.append(('S', pos, (nr, nc), desc))
        else:
            for wolf in ['1', '2', '3', '4']:
                pos = self.get_piece_pos(wolf)
                if pos:
                    dirs = [(1, -1, "Влево"), (1, 1, "Вправо")]
                    for dr, dc, desc in dirs:
                        nr, nc = pos[0] + dr, pos[1] + dc
                        if 0 <= nr < 8 and 0 <= nc < 8 and self.board[nr][nc] == '.':
                            moves.append((wolf, pos, (nr, nc), f"Волк {wolf}: {desc}"))
        return moves

    def execute_move(self, move):
        piece, start, end, _ = move
        self.board[start[0]][start[1]] = '.'
        self.board[end[0]][end[1]] = piece
        if not self.check_win():
            self.turn = 'W' if self.turn == 'S' else 'S'

    def check_win(self):
        s_pos = self.get_piece_pos('S')
        if s_pos and s_pos[0] == 0:
            self.winner = 'S'
            return True
        if len(self.get_all_possible_moves()) == 0:
            self.winner = 'W' if self.turn == 'S' else 'S'
            return True
        return False

def print_board(board):
    out = "\n    A   B   C   D   E   F   G   H\n  +---+---+---+---+---+---+---+---+\n"
    for r in range(8):
        row = f"{8-r} |"
        for c in range(8):
            cell = board[r][c]
            row += f" {cell if cell != '.' else ' '} |"
        out += row + f" {8-r}\n  +---+---+---+---+---+---+---+---+\n"
    out += "    A   B   C   D   E   F   G   H\n"
    print(out)

def play_game():
    model = GameModel()
    while not model.check_win():
        print_board(model.board)
        moves = model.get_all_possible_moves()
        
        if not moves: break

        if len(moves) == 1:
            print(f"(!) Автоматический ход: {moves[0][3]}")
            model.execute_move(moves[0])
            continue

        print(f"--- Ход {model.turn} ---")
        for i, m in enumerate(moves):
            print(f"{i + 1}. {m[3]}")

        while True:
            choice = input("\nВыбор (номер или 'exit'): ").strip().lower()
            if choice == 'exit': return
            try:
                idx = int(choice) - 1
                if 0 <= idx < len(moves):
                    model.execute_move(moves[idx])
                    break
            except ValueError: pass

    print_board(model.board)
    print(f"ПОБЕДА: {model.winner}")
    return model.winner

class TestGame(unittest.TestCase):
    def setUp(self):
        self.model = GameModel()

    def test_logic_initial(self):
        self.assertEqual(len(self.model.get_all_possible_moves()), 1)

    def test_sheep_win(self):
        self.model.board[1][2] = 'S'
        move = ('S', (1, 2), (0, 1), "Win")
        self.model.execute_move(move)
        self.assertEqual(self.model.winner, 'S')

    def test_block_win(self):
        self.model.board[7][0] = 'S'
        self.model.board[6][1] = '1'
        self.model.turn = 'S'
        self.assertTrue(self.model.check_win())
        self.assertEqual(self.model.winner, 'W')

    @patch('builtins.input', side_effect=['1', 'exit'])
    def test_input_and_auto_move(self, mock_input):
        model = GameModel()
        moves = model.get_all_possible_moves()
        self.assertEqual(len(moves), 1)
        model.execute_move(moves[0])
        self.assertEqual(model.turn, 'W')

    @patch('builtins.input', side_effect=['exit'])
    def test_exit(self, mock_input):
        self.assertIsNone(play_game())

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'test':
        suite = unittest.TestLoader().loadTestsFromTestCase(TestGame)
        unittest.TextTestRunner(verbosity=2).run(suite)
    else:
        play_game()