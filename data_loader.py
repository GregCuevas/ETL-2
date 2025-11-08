import json
import os
from datetime import datetime
from typing import List, Dict, Any
import logging

class DataLoader:
    """
    Carga datos extraídos en el área de staging.
    Guarda en formato JSON para procesamiento posterior.
    """
    
    def __init__(self, output_path: str, logger: logging.Logger):
        """
        Inicializa el cargador de datos.
        
        Args:
            output_path: Ruta de salida para archivos staging
            logger: Logger para registrar eventos
        """
        self.output_path = output_path
        self.logger = logger
        
        # Crear directorio si no existe
        os.makedirs(output_path, exist_ok=True)
    
    def load_to_staging(self, data: List[Dict[str, Any]], source_name: str) -> bool:
        """
        Guarda datos en staging como archivo JSON.
        
        Args:
            data: Lista de registros a guardar
            source_name: Nombre de la fuente de datos
            
        Returns:
            True si se guardó exitosamente, False en caso contrario
        """
        try:
            if not data:
                self.logger.warning(f"No hay datos para cargar de {source_name}")
                return False
            
            # Generar nombre de archivo con timestamp
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"{source_name}_{timestamp}.json"
            filepath = os.path.join(self.output_path, filename)
            
            # Crear estructura con metadata
            staging_data = {
                'metadata': {
                    'source': source_name,
                    'timestamp': timestamp,
                    'record_count': len(data),
                    'extraction_date': datetime.now().isoformat()
                },
                'data': data
            }
            
            # Guardar como JSON
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(staging_data, f, ensure_ascii=False, indent=2)
            
            file_size = os.path.getsize(filepath) / 1024  # KB
            self.logger.info(f"✅ Datos guardados en staging: {filename} ({file_size:.2f} KB)")
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Error al guardar en staging: {str(e)}")
            return False
    
    def get_staging_files(self) -> List[str]:
        """
        Lista archivos en el área de staging.
        
        Returns:
            Lista de nombres de archivos
        """
        try:
            files = [f for f in os.listdir(self.output_path) if f.endswith('.json')]
            return files
        except Exception as e:
            self.logger.error(f"Error al listar archivos staging: {str(e)}")
            return []
    
    def clean_staging_area(self, older_than_days: int = 7):
        """
        Limpia archivos antiguos del staging.
        
        Args:
            older_than_days: Eliminar archivos más antiguos que X días
        """
        try:
            import time
            current_time = time.time()
            days_in_seconds = older_than_days * 86400
            
            for filename in os.listdir(self.output_path):
                filepath = os.path.join(self.output_path, filename)
                if os.path.isfile(filepath):
                    file_age = current_time - os.path.getmtime(filepath)
                    if file_age > days_in_seconds:
                        os.remove(filepath)
                        self.logger.info(f"🗑️ Archivo antiguo eliminado: {filename}")
        
        except Exception as e:
            self.logger.error(f"Error al limpiar staging: {str(e)}")