#!/usr/bin/env python3
"""
Script de prueba para verificar la carga de sprites de la nave
"""
import os
import sys
import pygame
from jugador import Nave, AnimatedSprite
from mejoras import SistemaMejoras
from habilidades import SistemaHabilidades
from game_state import state

# Inicializar pygame
pygame.init()
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Test Sprites Nave")

# Crear sistemas de prueba
mejoras = SistemaMejoras()
mejoras.vidas_iniciales = 2  # Nivel 1
mejoras.vidas_max = 5  # Nivel 1
mejoras.velocidad = 1  # Nivel 1
mejoras.daño = 1  # Nivel 1
mejoras.canones_extra = 0

habilidades = SistemaHabilidades()

# Crear nave
print("=" * 60)
print("PRUEBA DE SPRITES DE NAVE")
print("=" * 60)

nave = Nave(mejoras, habilidades)

# Verificar sprite principal
print("\n1. SPRITE PRINCIPAL:")
print(f"   - Cargado: {nave.sprite.loaded}")
print(f"   - Frames: {len(nave.sprite.frames)}")
if nave.sprite.loaded:
    print(f"   - Tamaño: {nave.sprite.frames[0].get_size()}")

# Verificar sprites de daño
print("\n2. SPRITES DE DAÑO:")
print(f"   - Sprites cargados: {len(nave.sprites_daño)}")
for key, sprite in nave.sprites_daño.items():
    print(f"   - {key}: {sprite.loaded} ({len(sprite.frames)} frames)")

# Verificar sprite de motor
print("\n3. SPRITES DE MOTOR:")
print(f"   - Tipos cargados: {len(nave.sprites_motor)}")
for key, sprite in nave.sprites_motor.items():
    print(f"   - {key}: {sprite.loaded} ({len(sprite.frames)} frames)")
if nave.sprites_motor:
    primer = next(iter(nave.sprites_motor.values()))
    if primer.loaded:
        print(f"   - Tamaño ejemplo: {primer.frames[0].get_size()}")

# Verificar sprites de escudo
print("\n4. SPRITES DE ESCUDO:")
print(f"   - Tipos cargados: {len(nave.sprites_escudo)}")
for key, sprite in nave.sprites_escudo.items():
    print(f"   - {key}: {sprite.loaded} ({len(sprite.frames)} frames)")
if nave.sprites_escudo:
    primer = next(iter(nave.sprites_escudo.values()))
    if primer.loaded:
        print(f"   - Tamaño ejemplo: {primer.frames[0].get_size()}")

# Verificar sprites de armas (overlays montados)
print("\n5. SPRITES DE ARMAS (OVERLAY):")
print(f"   - Overlays cargados: {len(nave.sprites_arma_visual)}")
for key, surf in nave.sprites_arma_visual.items():
    print(f"   - {key}: {surf.get_size()}")

# Probar cambio de sprite por daño
print("\n6. PRUEBA DE CAMBIO POR DAÑO:")
print(f"   - Vidas iniciales: {nave.vidas}/{nave.vidas_max}")
print(f"   - Sprite actual: {nave.sprite}")

# Simular daño
print("\n   Simulando daño...")
for i in range(3):
    nave.recibir_daño()
    ratio = nave.vidas / nave.vidas_max
    print(f"   - Después de daño {i+1}: {nave.vidas}/{nave.vidas_max} ({ratio*100:.0f}%)")

# Bucle de visualización
print("\n7. VISUALIZACIÓN:")
print("   - Se abrirá una ventana mostrando la nave")
print("   - Usa FLECHAS para mover")
print("   - Presiona Q para salir")
print("=" * 60)

clock = pygame.time.Clock()
running = True
frame_count = 0

while running:
    dt = clock.tick(60) / 1000.0
    ta = pygame.time.get_ticks()
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_q:
                running = False
    
    # Movimiento de prueba
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT]:
        nave.x -= nave.vel
    if keys[pygame.K_RIGHT]:
        nave.x += nave.vel
    if keys[pygame.K_UP]:
        nave.y -= nave.vel
    if keys[pygame.K_DOWN]:
        nave.y += nave.vel
    
    # Limitar a pantalla
    nave.x = max(0, min(800 - 50, nave.x))
    nave.y = max(0, min(600 - 40, nave.y))
    
    # Dibujar
    screen.fill((10, 10, 20))
    
    # Info en pantalla
    font = pygame.font.SysFont("monospace", 16)
    info = [
        f"Vidas: {nave.vidas}/{nave.vidas_max}",
        f"FPS: {int(clock.get_fps())}",
        "FLECHAS: Mover | Q: Salir"
    ]
    for i, text in enumerate(info):
        surf = font.render(text, True, (255, 255, 255))
        screen.blit(surf, (10, 10 + i * 20))
    
    # Dibujar nave
    nave.dibujar(screen, ta)
    
    pygame.display.flip()
    frame_count += 1

pygame.quit()
print("\n✓ Prueba completada")
print("=" * 60)