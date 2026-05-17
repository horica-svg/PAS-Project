import numpy as np
import glfw
from pyrr import matrix44

class Camera:
    def __init__(self, screen_width, screen_height):
        self.pos = np.array([0.0, 5.0, 15.0], dtype=np.float32)
        self.front = np.array([0.0, -0.3, -1.0], dtype=np.float32)
        self.up = np.array([0.0, 1.0, 0.0], dtype=np.float32)
        
        self.yaw = -90.0
        self.pitch = -15.0
        self.last_x = screen_width / 2.0
        self.last_y = screen_height / 2.0
        self.first_mouse = True
        self.speed = 10.0

    def process_keyboard(self, window, delta_time):
        velocity = self.speed * delta_time
        
        if glfw.get_key(window, glfw.KEY_W) == glfw.PRESS:
            self.pos += velocity * self.front
        if glfw.get_key(window, glfw.KEY_S) == glfw.PRESS:
            self.pos -= velocity * self.front
        if glfw.get_key(window, glfw.KEY_A) == glfw.PRESS:
            right = np.cross(self.front, self.up)
            self.pos -= (right / np.linalg.norm(right)) * velocity
        if glfw.get_key(window, glfw.KEY_D) == glfw.PRESS:
            right = np.cross(self.front, self.up)
            self.pos += (right / np.linalg.norm(right)) * velocity
        if glfw.get_key(window, glfw.KEY_SPACE) == glfw.PRESS:
            self.pos += velocity * self.up
        if glfw.get_key(window, glfw.KEY_LEFT_SHIFT) == glfw.PRESS:
            self.pos -= velocity * self.up
        if glfw.get_key(window, glfw.KEY_ESCAPE) == glfw.PRESS:
            glfw.set_window_should_close(window, True)

    def process_mouse(self, xpos, ypos):
        if self.first_mouse:
            self.last_x = xpos
            self.last_y = ypos
            self.first_mouse = False
            
        xoffset = (xpos - self.last_x) * 0.1
        yoffset = (self.last_y - ypos) * 0.1 # Inversat (Y crește în jos)
        self.last_x = xpos
        self.last_y = ypos
        
        self.yaw += xoffset
        self.pitch = max(-89.0, min(89.0, self.pitch + yoffset))
            
        front = np.array([
            np.cos(np.radians(self.yaw)) * np.cos(np.radians(self.pitch)),
            np.sin(np.radians(self.pitch)),
            np.sin(np.radians(self.yaw)) * np.cos(np.radians(self.pitch))
        ])
        self.front = front / np.linalg.norm(front)

    def get_view_matrix(self):
        return matrix44.create_look_at(self.pos, self.pos + self.front, self.up)