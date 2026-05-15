import numpy as np
from terrain_manager import get_height

def generate_city_roads(iterations=6):
    state = "[X][+X][++X][-X]" # Pornim rețeaua în 4 direcții opuse din punctul (0,0)
    rules = {
        "X": "F[-X][+X]F[++X][--X]X",
        "F": "FF"}
    length = 1.2
    angle_step = 90
    
    for _ in range(iterations):
        state = "".join([rules.get(c, c) for c in state])

    vertices = []
    stack = []
    curr_pos = np.array([0.0, 0.0])
    curr_angle = 0  

    for char in state:
        if char == "F":
            rad = np.radians(curr_angle)
            new_pos = curr_pos + np.array([np.cos(rad), np.sin(rad)]) * length
            
            y1 = get_height(curr_pos[0], curr_pos[1])
            y2 = get_height(new_pos[0], new_pos[1])
            
            vertices.extend([curr_pos[0], y1, curr_pos[1], new_pos[0], y2, new_pos[1]])
            curr_pos = new_pos
        elif char == "+":
            curr_angle += angle_step
        elif char == "-":
            curr_angle -= angle_step
        elif char == "[":
            stack.append((np.copy(curr_pos), curr_angle))
        elif char == "]":
            curr_pos, curr_angle = stack.pop()

    return np.array(vertices, dtype=np.float32)