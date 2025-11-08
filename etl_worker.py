import json
import time
from typing import Dict, Any, List
from datetime import datetime

from extractors import CsvExtractor, DatabaseExtractor, ApiExtractor
from data_loader import DataLoader
from logger_service import LoggerService

class ETLWorker:
    """
    Worker principal que coordina el proceso ETL.
    Orquesta la extracción de múltiples fuentes de datos.
    """
    
    def __init__(self, config_path: str = 'config/config.json'):
        """
        Inicializa el worker ETL.
        
        Args:
            config_path: Ruta del archivo de configuración
        """
        self.config = self._load_config(config_path)
        self.logger_service = LoggerService(
            self.config['logging']['log_path'],
            self.config['logging']['level']
        )
        self.logger = self.logger_service.get_logger()
        self.data_loader = DataLoader(
            self.config['staging']['output_path'],
            self.logger
        )
        self.extractors = []
        self._initialize_extractors()
    
    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """
        Carga la configuración desde JSON.
        
        Args:
            config_path: Ruta del archivo de configuración
            
        Returns:
            Diccionario con la configuración
        """
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"❌ Error al cargar configuración: {e}")
            raise
    
    def _initialize_extractors(self):
        """
        Inicializa los extractores según la configuración.
        """
        sources = self.config['sources']
        
        # CSV Extractor
        if sources['csv']['enabled']:
            self.extractors.append({
                'name': 'CSV',
                'extractor': CsvExtractor(sources['csv'], self.logger)
            })
        
        # Database Extractor
        if sources['database']['enabled']:
            self.extractors.append({
                'name': 'Database',
                'extractor': DatabaseExtractor(sources['database'], self.logger)
            })
        
        # API Extractor
        if sources['api']['enabled']:
            self.extractors.append({
                'name': 'API',
                'extractor': ApiExtractor(sources['api'], self.logger)
            })
        
        self.logger.info(f"✅ Inicializados {len(self.extractors)} extractores")
    
    def run_extraction(self) -> Dict[str, Any]:
        """
        Ejecuta el proceso completo de extracción.
        
        Returns:
            Diccionario con resultados de la extracción
        """
        start_time = time.time()
        self.logger_service.log_etl_start()
        
        results = {
            'success': True,
            'timestamp': datetime.now().isoformat(),
            'sources': {},
            'total_records': 0
        }
        
        try:
            # Ejecutar cada extractor
            for extractor_info in self.extractors:
                name = extractor_info['name']
                extractor = extractor_info['extractor']
                
                self.logger.info(f"\n📥 Extrayendo de: {name}")
                
                # Extraer datos
                data = extractor.extract()
                record_count = len(data)
                
                # Guardar en staging si hay datos
                if data:
                    load_success = self.data_loader.load_to_staging(data, name.lower())
                    results['sources'][name] = {
                        'records': record_count,
                        'loaded': load_success
                    }
                    results['total_records'] += record_count
                    
                    self.logger_service.log_extraction_summary(name, record_count)
                else:
                    results['sources'][name] = {
                        'records': 0,
                        'loaded': False
                    }
                    self.logger.warning(f"⚠️ No se extrajeron datos de {name}")
            
            # Verificar si se extrajeron datos
            if results['total_records'] == 0:
                results['success'] = False
                self.logger.error("❌ No se extrajo ningún dato de las fuentes")
        
        except Exception as e:
            results['success'] = False
            results['error'] = str(e)
            self.logger.error(f"❌ Error durante la extracción: {str(e)}")
        
        finally:
            duration = time.time() - start_time
            results['duration_seconds'] = round(duration, 2)
            self.logger_service.log_etl_end(results['success'], duration)
        
        return results
    
    def get_status(self) -> Dict[str, Any]:
        """
        Obtiene el estado actual del worker.
        
        Returns:
            Diccionario con información de estado
        """
        return {
            'extractors_count': len(self.extractors),
            'extractors': [e['name'] for e in self.extractors],
            'staging_files': self.data_loader.get_staging_files()
        }