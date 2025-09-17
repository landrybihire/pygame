import heapq
import random
from config import *
from models import *

# --- AI Controller ---
class AIController:
    def __init__(self, grid_width, grid_height, segment_size):
        self.grid_width = grid_width
        self.grid_height = grid_height
        self.segment_size = segment_size

    def a_star_pathfinding(self, start, end, obstacles):
        open_set = []
        heapq.heappush(open_set, (0, start))
        came_from = {}
        g_score = {start: 0}
        f_score = {start: self.heuristic(start, end)}

        while open_set:
            _, current = heapq.heappop(open_set)

            if current == end:
                path = []
                while current in came_from:
                    path.append(current)
                    current = came_from[current]
                return path[::-1]

            for dx, dy in [(0, -self.segment_size), (0, self.segment_size), (-self.segment_size, 0), (self.segment_size, 0)]:
                neighbor = (current[0] + dx, current[1] + dy)

                if not (0 <= neighbor[0] < self.grid_width and 0 <= neighbor[1] < self.grid_height):
                    continue
                if neighbor in obstacles:
                    continue

                tentative_g_score = g_score[current] + self.segment_size
                if neighbor not in g_score or tentative_g_score < g_score[neighbor]:
                    came_from[neighbor] = current
                    g_score[neighbor] = tentative_g_score
                    f_score[neighbor] = tentative_g_score + self.heuristic(neighbor, end)
                    if neighbor not in [i[1] for i in open_set]:
                        heapq.heappush(open_set, (f_score[neighbor], neighbor))
        return None # No path found

    def heuristic(self, a, b):
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    def get_next_direction(self, current_snake, opponent_snake, target, difficulty):
        randomness = AI_RANDOMNESS[difficulty]
        
        head = current_snake.head
        obstacles = current_snake.trail | opponent_snake.trail

        # --- Lissage de trajectoire ---
        if current_snake.path:
            next_pos = current_snake.path[0]
            # Vérifie si le chemin est toujours valide (non obstrué)
            if next_pos not in obstacles:
                current_snake.path.pop(0)
                return self.get_direction_from_pos(head, next_pos)

        # --- Logique de décision principale ---
        
        # 1. Tente de trouver un chemin vers la cible
        if target:
            current_snake.path = self.a_star_pathfinding(head, target, obstacles)

            if current_snake.path and len(current_snake.path) > 0:
                # Si un chemin est trouvé, le suivre
                next_pos = current_snake.path.pop(0)
                return self.get_direction_from_pos(head, next_pos)
        
        # 2. Si aucun chemin vers la cible, passer en mode survie
        safe_moves = self.get_safe_moves(head, obstacles)
        if not safe_moves:
            return current_snake.direction # Totalement bloqué

        # Évalue chaque direction sûre pour voir laquelle offre le plus d'espace (vision à long terme)
        best_move = max(safe_moves, key=lambda move: self.evaluate_space_with_flood_fill(head, move, obstacles))
        return best_move

    def get_direction_from_pos(self, head, next_pos):
        if next_pos[0] > head[0]: return 'RIGHT'
        if next_pos[0] < head[0]: return 'LEFT'
        if next_pos[1] > head[1]: return 'DOWN'
        if next_pos[1] < head[1]: return 'UP'
        return None

    def evaluate_space_with_flood_fill(self, start_pos, move, obstacles):
        """
        Calcule la taille de l'espace accessible à partir d'un mouvement.
        Utilise un algorithme de type Breadth-First Search (BFS) pour "remplir" la zone.
        """
        q = []
        visited = set()

        # Trouve la première case dans la direction du mouvement
        dx, dy = {'UP': (0, -1), 'DOWN': (0, 1), 'LEFT': (-1, 0), 'RIGHT': (1, 0)}[move]
        first_step = (start_pos[0] + dx * self.segment_size, start_pos[1] + dy * self.segment_size)

        if first_step in obstacles:
            return 0

        q.append(first_step)
        visited.add(first_step)
        count = 0
        
        # Limite la recherche pour éviter de ralentir le jeu
        while q and count < AI_FLOOD_FILL_LIMIT:
            current = q.pop(0)
            count += 1

            for move_dx, move_dy in [(0, -self.segment_size), (0, self.segment_size), (-self.segment_size, 0), (self.segment_size, 0)]:
                neighbor = (current[0] + move_dx, current[1] + move_dy)

                if neighbor not in visited and 0 <= neighbor[0] < self.grid_width and 0 <= neighbor[1] < self.grid_height and neighbor not in obstacles:
                    visited.add(neighbor)
                    q.append(neighbor)
        return count

    def get_safe_moves(self, head, obstacles):
        safe = []
        for move, (dx, dy) in {'UP': (0, -1), 'DOWN': (0, 1), 'LEFT': (-1, 0), 'RIGHT': (1, 0)}.items():
            neighbor = (head[0] + dx * self.segment_size, head[1] + dy * self.segment_size)
            if 0 <= neighbor[0] < self.grid_width and 0 <= neighbor[1] < self.grid_height and neighbor not in obstacles:
                safe.append(move)
        return safe