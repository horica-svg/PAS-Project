from OpenGL.GL import *
from OpenGL.GL.shaders import compileProgram, compileShader

building_vertex_src = """
#version 330 core
layout (location = 0) in vec3 aPos;
layout (location = 1) in mat4 instanceMatrix; // location 1, 2, 3, 4
layout (location = 5) in float aZoneID;

out float vHeight;
out float vBrightness;
out float vZoneID;
out vec3 vLocalPos;
out vec3 vSize;
out vec2 vBuildingPos;
out float vFogDepth;

uniform mat4 projection;
uniform mat4 view;

void main() {
    vec4 viewPos = view * instanceMatrix * vec4(aPos, 1.0);
    gl_Position = projection * viewPos;
    vFogDepth = length(viewPos.xyz);
    vHeight = instanceMatrix[1][1];
    vZoneID = aZoneID;
    vLocalPos = aPos; // Trimitem geometria de bază (nescalată) spre fragment shader
    
    // Extragem dimensiunile reale (scalarea) din matrice pentru a menține ferestrele pătrate
    vSize = vec3(length(instanceMatrix[0].xyz), length(instanceMatrix[1].xyz), length(instanceMatrix[2].xyz));
    vBuildingPos = instanceMatrix[3].xz; // Coordonata clădirii în spațiul lumii (pentru aleatorism unic)
    
    if (aPos.y >= 0.9) vBrightness = 1.0;
    else if (aPos.y <= 0.1) vBrightness = 0.0;
    else vBrightness = 0.7;
}
"""

building_fragment_src = """
#version 330 core
in float vBrightness;
in float vHeight;
in float vZoneID;
in vec3 vLocalPos;
in vec3 vSize;
in vec2 vBuildingPos;
in float vFogDepth;
out vec4 FragColor;
void main() {
    vec3 baseColor;

    // Zona 1: Central Business District (ID = 1.0) - Nuanțe de gri/albastru metalic
    if (vZoneID == 1.0) {
        vec3 lowColor = vec3(0.1, 0.15, 0.2);
        vec3 highColor = vec3(0.8, 0.8, 1.0);
        float normalizedHeight = clamp(vHeight / 12.0, 0.0, 1.0);
        baseColor = mix(lowColor, highColor, normalizedHeight);
    }
    // Zona 2: Rezidențial (ID = 2.0) - Nuanțe de cărămiziu/ocru
    else if (vZoneID == 2.0) {
        vec3 lowColor = vec3(0.4, 0.2, 0.1);
        vec3 highColor = vec3(0.8, 0.7, 0.6);
        float normalizedHeight = clamp(vHeight / 2.0, 0.0, 1.0);
        baseColor = mix(lowColor, highColor, normalizedHeight);
    }
    // Zona 3: Industrial (ID = 3.0) - Gri de beton
    else if (vZoneID == 3.0) {
        baseColor = vec3(0.3, 0.3, 0.35);
    }
    // Zona 4: Stâlpi de metal (ID = 4.0)
    else if (vZoneID == 4.0) {
        baseColor = vec3(0.15, 0.15, 0.16);
    }
    // Zona 5: Lampa iluminatului public (ID = 5.0)
    else {
        baseColor = vec3(1.0, 0.9, 0.5); // Lumină galben-caldă
    }
    
    vec3 finalColor;
    // Lampa strălucește automat ignorând umbrele (vBrightness)
    if (vZoneID == 5.0) {
        finalColor = baseColor;
    } else {
        finalColor = baseColor * vBrightness;
    }
    
    // --- GENERARE PROCEDURALĂ FERESTRE ---
    bool isWall = false;
    vec2 uv = vec2(0.0);
    
    // Verificăm dacă pixelul face parte din zidurile verticale (coordonatele locale X sau Z sunt la marginea de 0.5)
    // Înmulțim cu dimensiunile (vSize) ca ferestrele să nu se "întindă" ci să se repete uniform
    if (abs(vLocalPos.x) > 0.499) {
        uv = vec2(vLocalPos.z * vSize.z, vLocalPos.y * vSize.y);
        isWall = true;
    } else if (abs(vLocalPos.z) > 0.499) {
        uv = vec2(vLocalPos.x * vSize.x, vLocalPos.y * vSize.y);
        isWall = true;
    }
    
    // Desenăm ferestrele exclusiv pe blocurile rezidențiale și de business
    if (isWall && (vZoneID == 1.0 || vZoneID == 2.0)) {
        float density = (vZoneID == 1.0) ? 15.0 : 10.0; // Zgârie-norii au ferestre mai rare
        vec2 grid = fract(uv * density);
        
        // Conturăm rama ferestrei (arătăm doar interiorul limitat între 0.1 și 0.9 pentru ferestre mai mari)
        if (grid.x > 0.1 && grid.x < 0.9 && grid.y > 0.1 && grid.y < 0.9) {
            // Obținem o coordonată de bloc (ex: fereastra 3 de pe rândul 5)
            vec2 windowID = floor(uv * density);
            
            // Algoritm matematic hash pentru un număr pseudo-aleator. 
            // Folosește windowID și locația clădirii (vBuildingPos) ca tiparul să fie unic pe clădire
            float noiseVal = fract(sin(dot(windowID + vBuildingPos, vec2(12.9898, 78.233))) * 43758.5453);
            
            if (noiseVal > 0.85) { // 35% șansă ca o fereastră să fie aprinsă
                finalColor = mix(vec3(0.9, 0.8, 0.4), vec3(1.0, 0.9, 0.7), noiseVal); // Lumină caldă de interior
            } else {
                finalColor = baseColor * 0.15; // Fereastră neagră
            }
        }
    }
    
    // --- CEAȚĂ ATMOSFERICĂ (FOG) ---
    float fogDensity = 0.012;
    float fogFactor = exp(-pow(vFogDepth * fogDensity, 2.0));
    vec3 fogColor = vec3(0.23, 0.25, 0.28); // Culoarea orizontului din skybox
    FragColor = vec4(mix(fogColor, finalColor, clamp(fogFactor, 0.0, 1.0)), 1.0);
}
"""

road_vertex_src = """
#version 330 core
layout (location = 0) in vec3 aPos; // Acum primim coordonate complete 3D (x, y, z)

out vec3 vWorldPos;
out float vFogDepth;

uniform mat4 projection;
uniform mat4 view;

void main() {
    vec4 viewPos = view * vec4(aPos, 1.0);
    gl_Position = projection * viewPos;
    vFogDepth = length(viewPos.xyz);
    vWorldPos = aPos;
}
"""

road_fragment_src = """
#version 330 core
in vec3 vWorldPos;
in float vFogDepth;
out vec4 FragColor;

uniform int uIsSidewalk;

// Funcții de noise pentru textura granulată a asfaltului
float hash(vec2 p) {
    p = fract(p * vec2(0.3183099, 0.3678794));
    p *= 17.0;
    return fract(p.x * p.y * (p.x + p.y));
}

float noise(vec2 x) {
    vec2 i = floor(x); vec2 f = fract(x);
    f = f * f * (3.0 - 2.0 * f);
    return mix(mix(hash(i + vec2(0.0, 0.0)), hash(i + vec2(1.0, 0.0)), f.x),
               mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

void main() {
    vec3 finalColor;
    
    if (uIsSidewalk == 1) {
        // Culoare trotuar (beton)
        vec3 concreteColor = vec3(0.5, 0.5, 0.52);
        
        float n = noise(vWorldPos.xz * 200.0);
        concreteColor -= n * 0.05;
        
        // Linii de dale (paving slabs)
        float tileX = fract(vWorldPos.x * 5.0);
        float tileZ = fract(vWorldPos.z * 5.0);
        if (tileX < 0.1 || tileZ < 0.1) {
            concreteColor *= 0.8; // Rosturi mai închise la culoare
        }
        finalColor = concreteColor;
    } else {
        vec3 asphaltColor = vec3(0.18, 0.18, 0.20); // Gri de asfalt
        
        float n = noise(vWorldPos.xz * 150.0);
        asphaltColor -= n * 0.06;
        
        float dist = vWorldPos.x + vWorldPos.z * 1.5;
        float dash = fract(dist * 0.8);
        
        finalColor = asphaltColor;
        if (dash > 0.85) {
            finalColor = vec3(0.85, 0.85, 0.85); // Vopsea albă pentru marcaj
        }
    }
    
    // --- CEAȚĂ ATMOSFERICĂ (FOG) ---
    float fogDensity = 0.012;
    float fogFactor = exp(-pow(vFogDepth * fogDensity, 2.0));
    vec3 fogColor = vec3(0.23, 0.25, 0.28);
    FragColor = vec4(mix(fogColor, finalColor, clamp(fogFactor, 0.0, 1.0)), 1.0);
}
"""

terrain_vertex_src = """
#version 330 core
layout (location = 0) in vec3 aPos;
out float vHeight;
out vec3 vWorldPos;
out float vFogDepth;

uniform mat4 projection;
uniform mat4 view;
void main() {
    vec4 viewPos = view * vec4(aPos, 1.0);
    gl_Position = projection * viewPos;
    vFogDepth = length(viewPos.xyz);
    vHeight = aPos.y;
    vWorldPos = aPos;
}
"""

terrain_fragment_src = """
#version 330 core
in float vHeight;
in vec3 vWorldPos;
in float vFogDepth;
out vec4 FragColor;

// Funcții pentru generarea procedurală a zgomotului 2D
float hash(vec2 p) {
    p = fract(p * vec2(0.3183099, 0.3678794));
    p *= 17.0;
    return fract(p.x * p.y * (p.x + p.y));
}

float noise(vec2 x) {
    vec2 i = floor(x); vec2 f = fract(x);
    f = f * f * (3.0 - 2.0 * f);
    return mix(mix(hash(i + vec2(0.0, 0.0)), hash(i + vec2(1.0, 0.0)), f.x),
               mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

void main() {
    vec3 dryColor = vec3(0.6, 0.55, 0.4);  // Pământ uscat (văi)
    vec3 grassColor = vec3(0.3, 0.5, 0.2); // Iarbă (zone medii)
    vec3 snowColor = vec3(0.9, 0.95, 1.0); // Zăpadă (vârfuri)
    
    // Trecerea de la uscat la iarbă (între altitudinea -2.0 și 0.0)
    float h1 = smoothstep(-2.0, 0.0, vHeight);
    vec3 baseColor = mix(dryColor, grassColor, h1);
    
    // Trecerea de la iarbă la zăpadă (între altitudinea 1.5 și 2.5)
    float h2 = smoothstep(1.5, 2.5, vHeight);
    baseColor = mix(baseColor, snowColor, h2);
    
    // Adăugăm detalii organice amestecând zgomot de diferite scări (frecvențe)
    float n1 = noise(vWorldPos.xz * 1.5);  // Pete mari (diferențe macro de relief)
    float n2 = noise(vWorldPos.xz * 15.0); // Pete mici (textura măruntă a ierbii/pământului)
    
    // Perturbăm ușor culoarea de bază
    vec3 finalColor = baseColor * (0.8 + 0.4 * n1) * (0.9 + 0.2 * n2);
    
    // --- CEAȚĂ ATMOSFERICĂ (FOG) ---
    float fogDensity = 0.012;
    float fogFactor = exp(-pow(vFogDepth * fogDensity, 2.0));
    vec3 fogColor = vec3(0.23, 0.25, 0.28);
    FragColor = vec4(mix(fogColor, finalColor, clamp(fogFactor, 0.0, 1.0)), 1.0);
}
"""

skybox_vertex_src = """
#version 330 core
layout (location = 0) in vec3 aPos;

out vec3 TexCoords;

uniform mat4 projection;
uniform mat4 view;

void main() {
    TexCoords = aPos;
    mat4 rotView = mat4(mat3(view)); // Eliminăm componenta de translație ca să pară la infinit
    vec4 pos = projection * rotView * vec4(aPos, 1.0);
    gl_Position = pos.xyww; // Plasăm mereu skybox-ul pe planul extrem de profunzime (Z = W -> Z/W = 1.0)
}
"""

skybox_fragment_src = """
#version 330 core
out vec4 FragColor;
in vec3 TexCoords;

uniform float time;

// Funcții pentru generarea procedurală a norilor (Zgomot 3D)
float hash(vec3 p) {
    p = fract(p * 0.3183099 + .1);
    p *= 17.0;
    return fract(p.x * p.y * p.z * (p.x + p.y + p.z));
}

float noise(vec3 x) {
    vec3 i = floor(x); vec3 f = fract(x);
    f = f * f * (3.0 - 2.0 * f);
    return mix(mix(mix(hash(i + vec3(0,0,0)), hash(i + vec3(1,0,0)), f.x),
                   mix(hash(i + vec3(0,1,0)), hash(i + vec3(1,1,0)), f.x), f.y),
               mix(mix(hash(i + vec3(0,0,1)), hash(i + vec3(1,0,1)), f.x),
                   mix(hash(i + vec3(0,1,1)), hash(i + vec3(1,1,1)), f.x), f.y), f.z);
}

float fbm(vec3 p) {
    float f = 0.0;
    f += 0.5000 * noise(p); p = p * 2.02;
    f += 0.2500 * noise(p); p = p * 2.03;
    f += 0.1250 * noise(p);
    return f;
}

void main() {
    vec3 dir = normalize(TexCoords);
    
    // Gradient atmosferic de bază
    vec3 skyColor = mix(vec3(0.5, 0.7, 1.0), vec3(0.15, 0.35, 0.8), clamp(dir.y, 0.0, 1.0));
    
    if (dir.y > 0.0) {
        // Proiectăm zgomotul pe un plan virtual de nori deasupra camerei
        vec3 p = dir * (2.0 / dir.y);
        p.z += time * 0.2; // Direcția vântului
        
        float n = fbm(p * 0.5);
        float cloudCover = 0.45;
        float cloudAlpha = smoothstep(cloudCover, cloudCover + 0.3, n);
        
        // Estompăm norii spre orizont pentru realism
        cloudAlpha *= clamp(dir.y * 3.0, 0.0, 1.0);
        
        skyColor = mix(skyColor, vec3(1.0, 1.0, 1.0), cloudAlpha);
    } else {
        // Culoarea ceții/solului sub orizont
        skyColor = mix(vec3(0.2, 0.2, 0.2), vec3(0.5, 0.7, 1.0), clamp(dir.y + 0.1, 0.0, 1.0));
    }
    
    FragColor = vec4(skyColor, 1.0);
}
"""

def create_building_shader():
    return compileProgram(
        compileShader(building_vertex_src, GL_VERTEX_SHADER),
        compileShader(building_fragment_src, GL_FRAGMENT_SHADER)
    )

def create_road_shader():
    return compileProgram(
        compileShader(road_vertex_src, GL_VERTEX_SHADER),
        compileShader(road_fragment_src, GL_FRAGMENT_SHADER)
    )

def create_terrain_shader():
    return compileProgram(
        compileShader(terrain_vertex_src, GL_VERTEX_SHADER),
        compileShader(terrain_fragment_src, GL_FRAGMENT_SHADER)
    )

def create_skybox_shader():
    return compileProgram(
        compileShader(skybox_vertex_src, GL_VERTEX_SHADER),
        compileShader(skybox_fragment_src, GL_FRAGMENT_SHADER)
    )