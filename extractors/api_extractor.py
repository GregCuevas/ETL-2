import requests
from typing import List, Dict, Any
import logging
from .base_extractor import BaseExtractor

class ApiExtractor(BaseExtractor):
    """
    Extractor para APIs REST.
    Usa requests para consumir endpoints HTTP.
    """
    
    def __init__(self, config: Dict[str, Any], logger: logging.Logger):
        """
        Inicializa el extractor de API.
        
        Args:
            config: Configuración con base_url, endpoint y timeout
            logger: Logger para registrar eventos
        """
        super().__init__(config, logger)
        self.base_url = config.get('base_url')
        self.endpoint = config.get('endpoint')
        self.timeout = config.get('timeout', 30)
        self.full_url = f"{self.base_url}{self.endpoint}"
    
    def extract(self) -> List[Dict[str, Any]]:
        """
        Extrae datos del API REST.
        
        Returns:
            Lista de diccionarios con los datos del API
        """
        try:
            self.logger.info(f"Iniciando extracción de API: {self.full_url}")
            
            # Realizar petición GET
            response = requests.get(
                self.full_url,
                timeout=self.timeout,
                headers={'User-Agent': 'ETL-Python-Client/1.0'}
            )
            
            # Verificar status code
            response.raise_for_status()
            
            # Parsear respuesta JSON
            data = response.json()
            
            # Si la respuesta no es una lista, convertirla
            if not isinstance(data, list):
                data = [data]
            
            # Limitar a 10 registros para el ejemplo
            data = data[:10]
            
            # Validar datos
            if self.validate_data(data):
                self.logger.info(f"✅ API extraída exitosamente: {len(data)} registros")
                return data
            
            return []
            
        except requests.exceptions.Timeout:
            self.logger.error(f"Timeout al conectar con API: {self.full_url}")
            return []
        
        except requests.exceptions.ConnectionError:
            self.logger.error(f"Error de conexión con API: {self.full_url}")
            return []
        
        except requests.exceptions.HTTPError as e:
            self.logger.error(f"Error HTTP al consumir API: {e.response.status_code}")
            return []
        
        except requests.exceptions.JSONDecodeError:
            self.logger.error("Error al decodificar respuesta JSON del API")
            return []
        
        except Exception as e:
            self.logger.error(f"Error inesperado al extraer de API: {str(e)}")
            return []
    
    def test_endpoint(self) -> bool:
        """
        Prueba que el endpoint del API esté disponible.
        
        Returns:
            True si el endpoint responde, False en caso contrario
        """
        try:
            response = requests.get(self.full_url, timeout=5)
            response.raise_for_status()
            self.logger.info(f"✅ Endpoint disponible: {self.full_url}")
            return True
        except Exception as e:
            self.logger.error(f"❌ Endpoint no disponible: {str(e)}")
            return False