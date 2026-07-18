# habilidades.py
# Escrito por Elma. ¡Ahora con los tiempos correctamente sincronizados!

HABILIDADES_DESBLOQUEABLES = ("dash", "batallon", "fuego_amigo", "fuego_concentrado", 
                              "barrido_cosmico", "escudo_absoluto", "tormenta_misiles",
                              "arma_auto_cannon", "arma_rockets", "arma_zapper", "arma_big_space_gun")

class SistemaHabilidades:
    def __init__(self):
        # Estados de desbloqueo (Necesarios para que el skill tree sepa qué has comprado)
        self.dash = False
        self.batallon = False
        self.fuego_amigo = False
        self.fuego_concentrado = False
        
        # Habilidades especiales (Ultimates)
        self.barrido_cosmico = False
        self.escudo_absoluto = False
        self.tormenta_misiles = False
        
        # Armas desbloqueadas
        self.arma_auto_cannon = False
        self.arma_rockets = False
        self.arma_zapper = False
        self.arma_big_space_gun = False
        
        # Configuración de la habilidad Dash (Tiempos en milisegundos)
        self.dash_disponible = True
        self.dash_timer = 0.0
        self.dash_cooldown = 3000.0  # 3 segundos
        
        # Configuración de Fuego Concentrado
        self.fuego_concentrado_carga = 0.0
        self.max_carga = 5000.0  # 5 segundos de carga máxima
        self.fuego_concentrado_cooldown = 0.0
        self.fuego_cooldown_max = 5000.0  # 5 segundos de cooldown
        
        # Configuración de Batallón
        self.batallon_cooldown = 0.0
        self.batallon_cooldown_max = 15000.0  # 15 segundos
        self.costo_activacion = 2000
        
        # Configuración de Habilidades Especiales (Ultimates)
        self.ultimate_barra = 0.0  # Barra de carga (0-100)
        self.ultimate_cooldown = 0.0  # Cooldown global de ultimates
        self.ultimate_cooldown_max = 30000.0  # 30 segundos de cooldown
        self.ultimate_activo = None  # None o el nombre del ultimate activo
        self.ultimate_duracion = 0.0  # Duración del ultimate activo

    def restablecer(self) -> None:
        for k in HABILIDADES_DESBLOQUEABLES:
            setattr(self, k, False)
        self.dash_disponible = True
        self.dash_timer = 0.0
        self.fuego_concentrado_carga = 0.0
        self.fuego_concentrado_cooldown = 0.0
        self.batallon_cooldown = 0.0
        self.ultimate_barra = 0.0
        self.ultimate_cooldown = 0.0
        self.ultimate_activo = None
        self.ultimate_duracion = 0.0

    def update(self, dt: float):
        # Resta el tiempo delta (en milisegundos) a los cooldowns activos
        if self.dash_timer > 0:
            self.dash_timer -= dt
            if self.dash_timer <= 0:
                self.dash_timer = 0.0
                self.dash_disponible = True
                
        if self.fuego_concentrado_cooldown > 0:
            self.fuego_concentrado_cooldown -= dt
            if self.fuego_concentrado_cooldown < 0:
                self.fuego_concentrado_cooldown = 0.0
                
        if self.batallon_cooldown > 0:
            self.batallon_cooldown -= dt
            if self.batallon_cooldown < 0:
                self.batallon_cooldown = 0.0
        
        # Actualizar cooldown de ultimates
        if self.ultimate_cooldown > 0:
            self.ultimate_cooldown -= dt
            if self.ultimate_cooldown < 0:
                self.ultimate_cooldown = 0.0
        
        # Actualizar duración de ultimate activo
        if self.ultimate_activo and self.ultimate_duracion > 0:
            self.ultimate_duracion -= dt
            if self.ultimate_duracion <= 0:
                self.ultimate_activo = None
                self.ultimate_duracion = 0.0

    def activar_dash(self) -> bool:
        if self.dash_disponible and self.dash: # Solo si está desbloqueado y disponible
            self.dash_disponible = False
            self.dash_timer = self.dash_cooldown
            return True
        return False

    def cargar_fuego_concentrado(self, dt: float) -> tuple[bool, bool]:
        self.fuego_concentrado_carga += dt
        
        explotó = self.fuego_concentrado_carga > self.max_carga
        listo = 0 < self.fuego_concentrado_carga <= self.max_carga
        
        return explotó, listo

    def disparar_fuego_concentrado(self) -> float:
        # Escala el daño (carga en ms convertida a segundos * 15) - más balas
        balas = (self.fuego_concentrado_carga / 1000.0) * 15.0
        self.fuego_concentrado_carga = 0.0
        self.fuego_concentrado_cooldown = self.fuego_cooldown_max
        
        return balas

    def usar_batallon(self, puntos: int) -> bool:
        if self.batallon and self.batallon_cooldown <= 0 and puntos >= self.costo_activacion:
            self.batallon_cooldown = self.batallon_cooldown_max
            return True
        return False
    
    def agregar_ultimate_barra(self, cantidad: float):
        """Agrega carga a la barra de ultimate (0-100)"""
        self.ultimate_barra = min(100.0, self.ultimate_barra + cantidad)
    
    def usar_ultimate(self, ultimate_nombre: str) -> bool:
        """Intenta usar un ultimate específico"""
        if self.ultimate_cooldown > 0:
            return False
        
        if not getattr(self, ultimate_nombre, False):
            return False
        
        if self.ultimate_barra < 100.0:
            return False
        
        # Activar el ultimate
        self.ultimate_activo = ultimate_nombre
        self.ultimate_barra = 0.0
        self.ultimate_cooldown = self.ultimate_cooldown_max
        
        # Configurar duración según el tipo
        if ultimate_nombre == "barrido_cosmico":
            self.ultimate_duracion = 2000.0  # 2 segundos de barrido
        elif ultimate_nombre == "escudo_absoluto":
            self.ultimate_duracion = 5000.0  # 5 segundos de escudo
        elif ultimate_nombre == "tormenta_misiles":
            self.ultimate_duracion = 3000.0  # 3 segundos de tormenta
        
        return True
