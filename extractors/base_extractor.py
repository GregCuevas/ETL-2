from abc import ABC, abstractmethod
from typing import Any, List, Dict
import logging

class BaseExtractor(ABC):
    """
    Clase base abstracta para todos los extractores.
    Implementa el patrón Strategy para diferentes fuentes de datos.
    """
    
    def __init__(self, config: Dict[str, Any], logger: logging.Logger):
        """
        Inicializa el extractor base.
        
        Args:
            config: Configuración específica del extractor
            logger: Logger para registrar eventos
        """
        self.config = config
        self.logger = logger
        self.data = []
    
    @abstractmethod
    def extract(self) -> List[Dict[str, Any]]:
        """
        Método abstracto que debe implementar cada extractor.
        Extrae datos de la fuente específica.
        
        Returns:
            Lista de diccionarios con los datos extraídos
        """
        pass
    
    def validate_data(self, data: List[Dict[str, Any]]) -> bool:
        """
        Valida que los datos extraídos no estén vacíos.
        
        Args:
            data: Datos a validar
            
        Returns:
            True si los datos son válidos, False en caso contrario
        """
        if not data:
            self.logger.warning(f"{self.__class__.__name__}: No se extrajeron datos")
            return False
        
        self.logger.info(f"{self.__class__.__name__}: Se extrajeron {len(data)} registros")
        return True
    
    def get_extractor_name(self) -> str:
        """
        Retorna el nombre del extractor.
        
        Returns:
            Nombre de la clase del extractor
        """
        return self.__class__.__name__