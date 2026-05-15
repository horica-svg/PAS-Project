import numpy as np

def get_height(x, z):
    """Generează înălțimea terenului folosind o combinație de sin și cos pentru a crea dealuri naturale."""
    # Combinăm diferite "frecvențe" de unde pentru a obține dealuri line dar neregulate
    wave1 = np.sin(x * 0.1) * 2.0
    wave2 = np.cos(z * 0.15) * 1.5
    wave3 = np.sin((x + z) * 0.05) * 1.0
    return wave1 + wave2 + wave3

def generate_terrain_mesh(size=160, resolution=150):
    """Generează un grid de triunghiuri pentru teren, eșantionând funcția get_height."""
    vertices = []
    half_size = size / 2.0
    step = size / resolution
    
    y_offset = -0.05 # Scufundăm invizibil pământul sub străzi pentru a preveni z-fighting-ul
    
    for i in range(resolution):
        for j in range(resolution):
            x0 = -half_size + i * step
            z0 = -half_size + j * step
            x1 = x0 + step
            z1 = z0 + step
            
            y00 = get_height(x0, z0) + y_offset
            y01 = get_height(x0, z1) + y_offset
            y10 = get_height(x1, z0) + y_offset
            y11 = get_height(x1, z1) + y_offset
            
            vertices.extend([x0, y00, z0,  x0, y01, z1,  x1, y10, z0]) # Triunghiul 1
            vertices.extend([x1, y10, z0,  x0, y01, z1,  x1, y11, z1]) # Triunghiul 2
            
    return np.array(vertices, dtype=np.float32)