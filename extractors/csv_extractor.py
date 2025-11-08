import pandas as pd
from typing import List, Dict, Any
import logging
import os
from .base_extractor import BaseExtractor

class CsvExtractor(BaseExtractor):
    """
    Extractor para archivos CSV.
    Lee y valida archivos CSV usando pandas.
    """
    
    def __init__(self, config: Dict[str, Any], logger: logging.Logger):
        """
        Inicializa el extractor de CSV.
        
        Args:
            config: Configuración con file_path y encoding
            logger: Logger para registrar eventos
        """
        super().__init__(config, logger)
        self.file_path = config.get('file_path')
        self.encoding = config.get('encoding', 'utf-8')
    
    def extract(self) -> List[Dict[str, Any]]:
        """
        Extrae datos del archivo CSV.
        
        Returns:
            Lista de diccionarios con los datos del CSV
        """
        try:
            self.logger.info(f"Iniciando extracción de CSV: {self.file_path}")
            
            # Validar que el archivo existe
            if not os.path.exists(self.file_path):
                self.logger.error(f"Archivo CSV no encontrado: {self.file_path}")
                return []
            
            # Leer CSV con pandas
            df = pd.read_csv(self.file_path, encoding=self.encoding)
            
            # Limpiar nombres de columnas (quitar espacios)
            df.columns = df.columns.str.strip()
            
            # Convertir a lista de diccionarios
            data = df.to_dict('records')
            
            # Validar datos
            if self.validate_data(data):
                self.logger.info(f"✅ CSV extraído exitosamente: {len(data)} registros")
                return data
            
            return []
            
        except pd.errors.EmptyDataError:
            self.logger.error(f"El archivo CSV está vacío: {self.file_path}")
            return []
        
        except pd.errors.ParserError as e:
            self.logger.error(f"Error al parsear CSV: {str(e)}")
            return []
        
        except Exception as e:
            self.logger.error(f"Error inesperado al extraer CSV: {str(e)}")
            return []
    
    def get_file_info(self) -> Dict[str, Any]:
        """
        Obtiene información del archivo CSV.
        
        Returns:
            Diccionario con información del archivo
        """
        if os.path.exists(self.file_path):
            size = os.path.getsize(self.file_path)
            return {
                'file_path': self.file_path,
                'exists': True,
                'size_bytes': size,
                'size_kb': round(size / 1024, 2)
            }
        return {'file_path': self.file_path, 'exists': False}