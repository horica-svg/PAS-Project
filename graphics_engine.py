from OpenGL.GL import *
import ctypes

class InstancedRenderer:
    def __init__(self, mesh_vertices, instance_matrices, zone_ids):
        self.instance_count = len(instance_matrices)
        self.vertex_count = len(mesh_vertices) // 3
        
        self.vao = glGenVertexArrays(1)
        glBindVertexArray(self.vao)
        
        self.vbo = glGenBuffers(1)
        glBindBuffer(GL_ARRAY_BUFFER, self.vbo)
        glBufferData(GL_ARRAY_BUFFER, mesh_vertices.nbytes, mesh_vertices, GL_STATIC_DRAW)
        
        glEnableVertexAttribArray(0)
        glVertexAttribPointer(0, 3, GL_FLOAT, GL_FALSE, 12, ctypes.c_void_p(0))
        
        self.instance_vbo = glGenBuffers(1)
        glBindBuffer(GL_ARRAY_BUFFER, self.instance_vbo)
        glBufferData(GL_ARRAY_BUFFER, instance_matrices.nbytes, instance_matrices, GL_STATIC_DRAW)
        
        for i in range(4):
            location = 1 + i
            glEnableVertexAttribArray(location)
            glVertexAttribPointer(location, 4, GL_FLOAT, GL_FALSE, 64, ctypes.c_void_p(i * 16))
            glVertexAttribDivisor(location, 1)

        # VBO și atribute pentru ID-urile de zonă
        self.zone_vbo = glGenBuffers(1)
        glBindBuffer(GL_ARRAY_BUFFER, self.zone_vbo)
        glBufferData(GL_ARRAY_BUFFER, zone_ids.nbytes, zone_ids, GL_STATIC_DRAW)
        
        glEnableVertexAttribArray(5) # Următorul location disponibil
        glVertexAttribPointer(5, 1, GL_FLOAT, GL_FALSE, 4, ctypes.c_void_p(0))
        glVertexAttribDivisor(5, 1)
            
        glBindVertexArray(0)

    def render(self):
        glBindVertexArray(self.vao)
        glDrawArraysInstanced(GL_TRIANGLES, 0, self.vertex_count, self.instance_count)
        glBindVertexArray(0)

class SimpleRenderer:
    """Gestionează VAO/VBO și randarea pentru un mesh simplu (fără instanțiere)."""
    def __init__(self, mesh_vertices, draw_mode=GL_TRIANGLES):
        self.vertex_count = len(mesh_vertices) // 3
        self.draw_mode = draw_mode
        
        self.vao = glGenVertexArrays(1)
        glBindVertexArray(self.vao)
        
        self.vbo = glGenBuffers(1)
        glBindBuffer(GL_ARRAY_BUFFER, self.vbo)
        glBufferData(GL_ARRAY_BUFFER, mesh_vertices.nbytes, mesh_vertices, GL_STATIC_DRAW)
        
        glEnableVertexAttribArray(0)
        glVertexAttribPointer(0, 3, GL_FLOAT, GL_FALSE, 12, ctypes.c_void_p(0))
        glBindVertexArray(0)

    def render(self):
        glBindVertexArray(self.vao)
        glDrawArrays(self.draw_mode, 0, self.vertex_count)
        glBindVertexArray(0)