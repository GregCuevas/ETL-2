import logging
import os
from datetime import datetime

class LoggerService:
    """
    Servicio centralizado de logging para el proceso ETL.
    Registra eventos en archivo y consola.
    """
    
    def __init__(self, log_path: str, level: str = "INFO"):
        """
        Inicializa el servicio de logging.
        
        Args:
            log_path: Ruta del archivo de log
            level: Nivel de logging (DEBUG, INFO, WARNING, ERROR)
        """
        self.log_path = log_path
        self.level = getattr(logging, level.upper(), logging.INFO)
        self.logger = None
        self._setup_logger()
    
    def _setup_logger(self):
        """
        Configura el logger con handlers para archivo y consola.
        """
        # Crear directorio de logs si no existe
        os.makedirs(os.path.dirname(self.log_path), exist_ok=True)
        
        # Crear logger
        self.logger = logging.getLogger('ETL_Logger')
        self.logger.setLevel(self.level)
        
        # Evitar duplicación de handlers
        if self.logger.handlers:
            return
        
        # Formato de log
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # Handler para archivo
        file_handler = logging.FileHandler(self.log_path, encoding='utf-8')
        file_handler.setLevel(self.level)
        file_handler.setFormatter(formatter)
        
        # Handler para consola
        console_handler = logging.StreamHandler()
        console_handler.setLevel(self.level)
        console_handler.setFormatter(formatter)
        
        # Agregar handlers
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
    
    def get_logger(self) -> logging.Logger:
        """
        Retorna el logger configurado.
        
        Returns:
            Logger de Python
        """
        return self.logger
    
    def log_etl_start(self):
        """Registra el inicio del proceso ETL."""
        self.logger.info("=" * 60)
        self.logger.info("🚀 INICIANDO PROCESO ETL")
        self.logger.info(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        self.logger.info("=" * 60)
    
    def log_etl_end(self, success: bool, duration: float):
        """
        Registra el fin del proceso ETL.
        
        Args:
            success: Si el proceso fue exitoso
            duration: Duración en segundos
        """
        status = "✅ COMPLETADO" if success else "❌ FALLIDO"
        self.logger.info("=" * 60)
        self.logger.info(f"{status} - Duración: {duration:.2f} segundos")
        self.logger.info("=" * 60)
    
    def log_extraction_summary(self, source: str, records: int):
        """
        Registra resumen de extracción.
        
        Args:
            source: Fuente de datos
            records: Número de registros extraídos
        """
        self.logger.info(f"📊 {source}: {records} registros extraídos")