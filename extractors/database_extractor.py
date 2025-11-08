from sqlalchemy import create_engine, text
from typing import List, Dict, Any
import logging
from .base_extractor import BaseExtractor

class DatabaseExtractor(BaseExtractor):
    """
    Extractor para bases de datos relacionales.
    Usa SQLAlchemy para conectar y consultar datos.
    """
    
    def __init__(self, config: Dict[str, Any], logger: logging.Logger):
        """
        Inicializa el extractor de base de datos.
        
        Args:
            config: Configuración con connection_string y table_name
            logger: Logger para registrar eventos
        """
        super().__init__(config, logger)
        self.connection_string = config.get('connection_string')
        self.table_name = config.get('table_name')
        self.engine = None
    
    def extract(self) -> List[Dict[str, Any]]:
        """
        Extrae datos de la base de datos.
        
        Returns:
            Lista de diccionarios con los datos de la tabla
        """
        try:
            self.logger.info(f"Iniciando extracción de BD: tabla {self.table_name}")
            
            # Crear engine de SQLAlchemy
            self.engine = create_engine(self.connection_string)
            
            # Ejecutar query
            query = text(f"SELECT * FROM {self.table_name}")
            
            with self.engine.connect() as connection:
                result = connection.execute(query)
                
                # Convertir resultados a lista de diccionarios
                columns = result.keys()
                data = [dict(zip(columns, row)) for row in result]
            
            # Validar datos
            if self.validate_data(data):
                self.logger.info(f"✅ BD extraída exitosamente: {len(data)} registros")
                return data
            
            return []
            
        except Exception as e:
            self.logger.error(f"Error al extraer de BD: {str(e)}")
            return []
        
        finally:
            if self.engine:
                self.engine.dispose()
    
    def test_connection(self) -> bool:
        """
        Prueba la conexión a la base de datos.
        
        Returns:
            True si la conexión es exitosa, False en caso contrario
        """
        try:
            engine = create_engine(self.connection_string)
            with engine.connect() as connection:
                connection.execute(text("SELECT 1"))
            engine.dispose()
            self.logger.info("✅ Conexión a BD exitosa")
            return True
        except Exception as e:
            self.logger.error(f"❌ Error de conexión a BD: {str(e)}")
            return False