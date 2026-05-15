import glfw
from OpenGL.GL import *
import numpy as np
from pyrr import matrix44

from shader_utils import create_building_shader, create_road_shader, create_skybox_shader, create_terrain_shader
from lSystem import generate_city_roads
from building_manager import generate_building_instances, generate_prop_instances
from terrain_manager import generate_terrain_mesh
from graphics_engine import InstancedRenderer, SimpleRenderer
from camera import Camera
from geometry import get_cube_mesh, get_skybox_mesh

def main():
    if not glfw.init():
        return
    
    glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 3)
    glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 3)
    glfw.window_hint(glfw.OPENGL_PROFILE, glfw.OPENGL_CORE_PROFILE)
    
    width, height = 1280, 720
    window = glfw.create_window(width, height, "City Generator", None, None)
    
    if not window:
        glfw.terminate()
        return
    
    glfw.make_context_current(window)
    
    camera = Camera(width, height)
    def mouse_callback(win, xpos, ypos):
        camera.process_mouse(xpos, ypos)
        
    glfw.set_cursor_pos_callback(window, mouse_callback)
    glfw.set_input_mode(window, glfw.CURSOR, glfw.CURSOR_DISABLED)
    glEnable(GL_DEPTH_TEST)
    
    print("Generating road network...")
    road_network = generate_city_roads(iterations=7)
    
    print("Generating building instances...")
    building_matrices, zone_ids = generate_building_instances(road_network)
    
    print("Generating street objects...")
    prop_matrices, prop_ids = generate_prop_instances(road_network)
    
    print("Generating terrain mesh...")
    terrain_mesh = generate_terrain_mesh(size=400, resolution=250)
    
    # --- Inițializare Renderere ---
    cube_mesh = get_cube_mesh()
    building_renderer = InstancedRenderer(cube_mesh, building_matrices, zone_ids)
    prop_renderer = InstancedRenderer(cube_mesh, prop_matrices, prop_ids) if len(prop_matrices) > 0 else None
    
    terrain_renderer = SimpleRenderer(terrain_mesh, GL_TRIANGLES)
    road_renderer = SimpleRenderer(road_network, GL_LINES)
    skybox_renderer = SimpleRenderer(get_skybox_mesh(), GL_TRIANGLES)

    # --- Inițializare Shadere ---
    building_shader = create_building_shader()
    road_shader = create_road_shader()
    skybox_shader = create_skybox_shader()
    terrain_shader = create_terrain_shader()
    
    projection = matrix44.create_perspective_projection_matrix(45.0, width/height, 0.1, 100.0)
    
    road_proj_loc = glGetUniformLocation(road_shader, "projection")
    road_view_loc = glGetUniformLocation(road_shader, "view")
    road_sidewalk_loc = glGetUniformLocation(road_shader, "uIsSidewalk")
    
    build_proj_loc = glGetUniformLocation(building_shader, "projection")
    build_view_loc = glGetUniformLocation(building_shader, "view")
    
    terrain_proj_loc = glGetUniformLocation(terrain_shader, "projection")
    terrain_view_loc = glGetUniformLocation(terrain_shader, "view")
    
    sky_proj_loc = glGetUniformLocation(skybox_shader, "projection")
    sky_view_loc = glGetUniformLocation(skybox_shader, "view")
    sky_time_loc = glGetUniformLocation(skybox_shader, "time")

    last_frame = glfw.get_time()
    
    while not glfw.window_should_close(window):
        current_time = glfw.get_time()
        delta_time = current_time - last_frame
        last_frame = current_time

        glfw.poll_events()
        camera.process_keyboard(window, delta_time)
        
        glClearColor(0.05, 0.05, 0.1, 1.0)
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        
        view = camera.get_view_matrix()
        
        # Randare Teren
        glUseProgram(terrain_shader)
        glUniformMatrix4fv(terrain_proj_loc, 1, GL_FALSE, projection)
        glUniformMatrix4fv(terrain_view_loc, 1, GL_FALSE, view)
        terrain_renderer.render()
        
        # Randare Drumuri (Trotuar + Asfalt)
        glUseProgram(road_shader)
        glUniformMatrix4fv(road_proj_loc, 1, GL_FALSE, projection)
        glUniformMatrix4fv(road_view_loc, 1, GL_FALSE, view)
        
        glDepthFunc(GL_LEQUAL)
        glUniform1i(road_sidewalk_loc, 1)
        glLineWidth(16.0) 
        road_renderer.render()
        
        glUniform1i(road_sidewalk_loc, 0)
        glLineWidth(10.0) 
        road_renderer.render()
        glDepthFunc(GL_LESS)
        
        # Randare Instanțiată (Clădiri + Obiecte Stradale)
        glUseProgram(building_shader)
        glUniformMatrix4fv(build_proj_loc, 1, GL_FALSE, projection)
        glUniformMatrix4fv(build_view_loc, 1, GL_FALSE, view)
        building_renderer.render()
        if prop_renderer:
            prop_renderer.render()
        
        # Randare Skybox
        glDepthFunc(GL_LEQUAL)
        glUseProgram(skybox_shader)
        glUniformMatrix4fv(sky_proj_loc, 1, GL_FALSE, projection)
        glUniformMatrix4fv(sky_view_loc, 1, GL_FALSE, view)
        glUniform1f(sky_time_loc, current_time)
        skybox_renderer.render()
        glDepthFunc(GL_LESS)
        
        glfw.swap_buffers(window)
        
    glfw.terminate()

if __name__ == "__main__":
    main()