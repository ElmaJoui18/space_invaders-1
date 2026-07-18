#!/usr/bin/env python3
"""
Script de prueba para verificar la carga de sprites de enemigos
"""
import os
import sys
import pygame
from alien import SpriteEnemigo, obtener_sistema_sprites
import constantes as c

# Inicializar pygame
pygame.init()
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Test Sprites Enemigos")

# Configurar constantes necesarias
c.E_A = 52
c.E_B = 36

print("=" * 60)
print("PRUEBA DE SPRITES DE ENEMIGOS")
print("=" * 60)

# Cargar sistema de sprites
print("\n1. CARGANDO SPRITES DE ENEMIGOS:")
sistema = obtener_sistema_sprites()
print(f"   - Sprites cargados: {len(sistema.sprites)}")

# Verificar cada tipo de enemigo
print("\n2. TIPOS DE ENEMIGOS MAPEADOS:")
for tipo, nombre in sistema.MAPEO_SPRITES.items():
    sprite = sistema.obtener_sprite(tipo)
    estado = "✓ Cargado" if sprite else "✗ No encontrado"
    if sprite:
        print(f"   - {tipo:15} -> {nombre:20} {estado} ({sprite.get_size()})")
    else:
        print(f"   - {tipo:15} -> {nombre:20} {estado}")

# Verificar sprites individuales
print("\n3. VERIFICACIÓN DE ARCHIVOS:")
base_path = os.path.join('sprites', 'enemigos_nivel_1-35', "Kla'ed", 'Base', 'PNGs')
print(f"   - Ruta base: {base_path}")
print(f"   - Existe: {os.path.exists(base_path)}")

if os.path.exists(base_path):
    archivos = [f for f in os.listdir(base_path) if f.endswith('.png')]
    print(f"   - Archivos PNG: {len(archivos)}")
    for archivo in sorted(archivos)[:5]:  # Mostrar primeros 5
        print(f"     * {archivo}")

# Bucle de visualización
print("\n4. VISUALIZACIÓN:")
print("   - Se abrirá una ventana mostrando los sprites")
print("   - Presiona Q para salir")
print("=" * 60)

clock = pygame.time.Clock()
running = True
frame_count = 0

# Crear enemigos de prueba
from alien import Enemy
enemigos_prueba = []
y_base = 100
for i, (tipo, _) in enumerate(sistema.MAPEO_SPRITES.items()):
    rect = pygame.Rect(100 + (i % 4) * 180, y_base + (i // 4) * 80, c.E_A, c.E_B)
    enemigos_prueba.append(Enemy(rect, 0, tipo, 10, {}))

while running:
    dt = clock.tick(60) / 1000.0
    ta = pygame.time.get_ticks()
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_q:
                running = False
    
    # Dibujar
    screen.fill((10, 10, 20))
    
    # Info en pantalla
    font = pygame.font.SysFont("monospace", 16)
    info = [
        f"Sprites cargados: {len(sistema.sprites)}",
        f"FPS: {int(clock.get_fps())}",
        "Q: Salir"
    ]
    for i, text in enumerate(info):
        surf = font.render(text, True, (255, 255, 255))
        screen.blit(surf, (10, 10 + i * 20))
    
    # Dibujar enemigos de prueba
    for i, enemigo in enumerate(enemigos_prueba):
        rect = enemigo.rect
        tipo = enemigo.tipo
        
        # Intentar dibujar sprite
        sprite = sistema.obtener_sprite(tipo)
        if sprite:
            screen.blit(sprite, rect)
        
        # Dibujar nombre del tipo
        nombre_font = pygame.font.SysFont("monospace", 12)
        nombre_surf = nombre_font.render(tipo, True, (255, 255, 255))
        screen.blit(nombre_surf, (rect.x, rect.y - 15))
    
    pygame.display.flip()
    frame_count += 1

pygame.quit()
print("\n✓ Prueba completada")
print("=" * 60)