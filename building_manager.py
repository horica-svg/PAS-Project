import numpy as np
from pyrr import matrix44
from terrain_manager import get_height

def create_transform_matrix(pos, angle, sx, sy, sz):
    scale_mat = matrix44.create_from_scale([sx, sy, sz])
    rotation_mat = matrix44.create_from_axis_rotation([0, 1, 0], angle)
    translation_mat = matrix44.create_from_translation([pos[0], pos[1], pos[2]])

    model = matrix44.multiply(scale_mat, rotation_mat)
    model = matrix44.multiply(model, translation_mat)
    return model

def generate_building_instances(road_vertices):
    # ACEASTA este lista în care colectăm toate matricile
    instance_matrices = [] 
    zone_ids = []
    
    occupied_grid = set()
    grid_size = 0.25 
    
    for i in range(0, len(road_vertices), 6):
        x1, y1, z1 = road_vertices[i], road_vertices[i+1], road_vertices[i+2]
        x2, y2, z2 = road_vertices[i+3], road_vertices[i+4], road_vertices[i+5]
        
        dir_vec = np.array([x2 - x1, z2 - z1])
        road_len = np.linalg.norm(dir_vec)
        if road_len < 0.01: continue
        
        dir_vec /= road_len
        perp_vec = np.array([-dir_vec[1], dir_vec[0]])
        angle = np.arctan2(dir_vec[1], dir_vec[0])
        
        # Ajustăm pasul pentru a lăsa spațiu între clădiri conform cerinței tale
        step = 1.2 
        for d in np.arange(0, road_len, step):
            if np.random.rand() > 0.4: continue
            
            road_pos = np.array([x1, z1]) + dir_vec * d
            dist_from_center = np.sqrt(road_pos[0]**2 + road_pos[1]**2)
            density = np.exp(-0.03 * dist_from_center) # Ajustat pentru noile blocuri mai mari
            
            if density < 0.002: continue

            # Pre-calculăm dimensiunile pentru a asigura un offset corect față de stradă
            if density > 0.4:
                zone_id = 1.0
                base_height = density * 6.0 + np.random.uniform(1.0, 3.0)
                width_x = 0.2 + (density * 0.25)
                width_z = width_x
            elif density > 0.08:
                zone_id = 2.0
                base_height = max(0.4, density * 2.0 + np.random.uniform(2.0, 0.6))
                width_x = 0.25 + (density * 0.1)
                width_z = width_x
            else: # density <= 0.08
                if np.random.rand() > 0.2:
                    continue # Sărim peste 80% din posibilele locații pentru a reduce masiv densitatea
                zone_id = 3.0
                base_height = np.random.uniform(0.3, 0.7)
                width_x = 0.5 + np.random.uniform(0.2, 0.6)
                width_z = 0.4 + np.random.uniform(0.1, 0.3)
            
            side = 1 if np.random.rand() > 0.5 else -1
            # Offset-ul garantează un spațiu curat de 0.35 față de centrul străzii + adâncimea clădirii
            offset_dist = 0.35 + (width_z / 2.0)
            pos = road_pos + perp_vec * offset_dist * side
            
            # Prevenire suprapunere (Spatial Hash)
            grid_x = int(np.floor(pos[0] / grid_size))
            grid_z = int(np.floor(pos[1] / grid_size))
            
            is_occupied = False
            for dx in [-1, 0, 1]:
                for dz in [-1, 0, 1]:
                    if (grid_x + dx, grid_z + dz) in occupied_grid:
                        is_occupied = True
                        break
                if is_occupied: break
            if is_occupied: continue
            
            occupied_grid.add((grid_x, grid_z))

            terrain_y = get_height(pos[0], pos[1])
            base_y = terrain_y - 0.5

            main_block = create_transform_matrix([pos[0], base_y, pos[1]], -angle, width_x, base_height + 0.5, width_z)
            instance_matrices.append(main_block)
            zone_ids.append(zone_id)
            
            # Adăugăm etaje superioare pentru CBD
            if zone_id == 1.0 and base_height > 7.0 and np.random.rand() > 0.4:
                top_height = base_height * np.random.uniform(0.3, 0.6)
                top_width = width_x * np.random.uniform(0.6, 0.9)
                top_block_y_pos = base_y + base_height + 0.5
                top_block = create_transform_matrix([pos[0], top_block_y_pos, pos[1]], -angle, top_width, top_height, top_width)
                instance_matrices.append(top_block)
                zone_ids.append(zone_id)
            
    # Returnăm array-ul NumPy final pentru OpenGL
    return np.array(instance_matrices, dtype=np.float32), np.array(zone_ids, dtype=np.float32)

def generate_prop_instances(road_vertices):
    """Generează obiecte de stradă (ex: stâlpi de iluminat) de-a lungul drumurilor."""
    instance_matrices = [] 
    zone_ids = []
    
    for i in range(0, len(road_vertices), 6):
        x1, y1, z1 = road_vertices[i], road_vertices[i+1], road_vertices[i+2]
        x2, y2, z2 = road_vertices[i+3], road_vertices[i+4], road_vertices[i+5]
        
        dir_vec = np.array([x2 - x1, z2 - z1])
        road_len = np.linalg.norm(dir_vec)
        if road_len < 0.01: continue
        
        dir_vec /= road_len
        perp_vec = np.array([-dir_vec[1], dir_vec[0]])
        angle = np.arctan2(dir_vec[1], dir_vec[0])
        
        step = 1.0 
        for d in np.arange(0.5, road_len, step):
            road_pos = np.array([x1, z1]) + dir_vec * d
            
            # Plasăm pe ambele părți ale străzii
            for side in [-1, 1]:
                if np.random.rand() > 0.3: continue # Sărim aleator peste unii stâlpi pentru un aspect mai natural
                    
                # 0.25 = Distanța de la centrul drumului spre marginea trotuarului
                offset_dist = 0.25 
                pos = road_pos + perp_vec * offset_dist * side
                
                terrain_y = get_height(pos[0], pos[1])
                base_y = terrain_y - 0.02 # Ușor înfipt în pământ
                
                # 1. Stâlpul propriu-zis (Id = 4.0)
                pole_mat = create_transform_matrix([pos[0], base_y, pos[1]], -angle, 0.015, 0.5, 0.015)
                instance_matrices.append(pole_mat)
                zone_ids.append(4.0)
                
                # 2. Lampa luminosă din vârf, alungită și aplecată spre axul drumului (Id = 5.0)
                lamp_pos = [pos[0] - perp_vec[0] * side * 0.03, base_y + 0.5, pos[1] - perp_vec[1] * side * 0.03]
                lamp_mat = create_transform_matrix(lamp_pos, -angle, 0.015, 0.015, 0.08)
                instance_matrices.append(lamp_mat)
                zone_ids.append(5.0)
                
    return np.array(instance_matrices, dtype=np.float32), np.array(zone_ids, dtype=np.float32)