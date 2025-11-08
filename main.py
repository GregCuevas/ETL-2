#!/usr/bin/env python3
"""
ETL Worker Service - Punto de entrada principal
Ejecuta el proceso de extracción de datos de múltiples fuentes
"""

import schedule
import time
import json
from etl_worker import ETLWorker

def run_etl_job():
    """
    Función que ejecuta el proceso ETL.
    """
    print("\n" + "="*60)
    print("🔄 Ejecutando trabajo ETL...")
    print("="*60 + "\n")
    
    # Crear y ejecutar worker
    worker = ETLWorker()
    results = worker.run_extraction()
    
    # Mostrar resumen
    print("\n" + "="*60)
    print("📊 RESUMEN DE EXTRACCIÓN")
    print("="*60)
    print(f"Estado: {'✅ EXITOSO' if results['success'] else '❌ FALLIDO'}")
    print(f"Total de registros: {results['total_records']}")
    print(f"Duración: {results['duration_seconds']} segundos")
    print("\nRegistros por fuente:")
    for source, info in results['sources'].items():
        print(f"  • {source}: {info['records']} registros")
    print("="*60 + "\n")

def run_once():
    """
    Ejecuta el ETL una sola vez (modo manual).
    """
    print("🚀 Modo: Ejecución única")
    run_etl_job()

def run_scheduled():
    """
    Ejecuta el ETL en modo programado (cada hora).
    """
    # Cargar configuración para obtener intervalo
    with open('config/config.json', 'r') as f:
        config = json.load(f)
    
    interval_minutes = config['schedule']['interval_minutes']
    
    print("⏰ Modo: Ejecución programada")
    print(f"📅 Intervalo: cada {interval_minutes} minutos")
    print("💡 Presiona Ctrl+C para detener\n")
    
    # Programar tarea
    schedule.every(interval_minutes).minutes.do(run_etl_job)
    
    # Ejecutar inmediatamente la primera vez
    run_etl_job()
    
    # Loop infinito
    try:
        while True:
            schedule.run_pending()
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\n⏹️ Worker detenido por el usuario")

def main():
    """
    Función principal que maneja los modos de ejecución.
    """
    print("\n" + "="*60)
    print("🎯 ETL WORKER SERVICE")
    print("="*60)
    print("\nSelecciona el modo de ejecución:")
    print("1. Ejecutar una vez (manual)")
    print("2. Ejecutar programado (cada hora)")
    print("3. Salir")
    
    choice = input("\nOpción (1-3): ").strip()
    
    if choice == '1':
        run_once()
    elif choice == '2':
        run_scheduled()
    elif choice == '3':
        print("👋 ¡Hasta pronto!")
    else:
        print("❌ Opción inválida")

if __name__ == "__main__":
    main()