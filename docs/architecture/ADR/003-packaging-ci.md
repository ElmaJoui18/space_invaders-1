# ADR 003: Empaquetado Multiplataforma y CI/CD

**Fecha:** 2026-07-17 (plan original: 1784250874123-packaging-exe-deb.md)
**Estado:** IMPLEMENTADO
**Commit:** cf9c0f0

## Contexto
Necesidad de distribuir el juego como ejecutables nativos: Windows (.exe via PyInstaller), Linux (.deb), y CI automatizado.

## Decisión
- `space-invaders-neo.spec` para PyInstaller (Windows)
- Empaquetado .deb para Linux (script + workflow)
- GitHub Actions workflow (`.github/workflows/ci.yml`) para:
  - Tests (pytest)
  - Lint (ruff)
  - Type check (mypy)
  - Build .exe y .deb en releases

## Consecuencias
- Distribución multiplataforma automatizada
- Quality gates en CI
- Limpieza de binarios grandes del repo (tools/, dist/) en commit cf9c0f0

## Referencias
- Plan original: `.kilo/plans/1784250874123-packaging-exe-deb.md` (archivado)
- Archivos: `space-invaders-neo.spec`, `.github/workflows/ci.yml`
