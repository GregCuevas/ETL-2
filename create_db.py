import sqlite3
import os

# Crear la carpeta si no existe
os.makedirs('data/source', exist_ok=True)

# Conectar a la base de datos (la crea si no existe)
conn = sqlite3.connect('data/source/reviews.db')
cursor = conn.cursor()

# Crear tabla
cursor.execute('''
CREATE TABLE IF NOT EXISTS reviews (
    id INTEGER PRIMARY KEY,
    fecha TEXT,
    usuario TEXT,
    producto TEXT,
    rating INTEGER,
    review TEXT,
    verificado INTEGER
)
''')

# Insertar datos de ejemplo
reviews_data = [
    (1, '2024-01-10', 'pedro_123', 'Laptop Lenovo', 4, 'Buena relacion calidad-precio', 1),
    (2, '2024-01-11', 'ana_tech', 'Mouse Razer', 5, 'El mejor mouse gaming que he probado', 1),
    (3, '2024-01-12', 'carlos_gamer', 'Teclado Corsair', 3, 'Las teclas son ruidosas', 0),
    (4, '2024-01-13', 'maria_dev', 'Monitor LG', 5, 'Excelente para programar', 1),
    (5, '2024-01-14', 'luis_designer', 'Tablet Wacom', 4, 'Muy precisa pero cara', 1),
    (6, '2024-01-15', 'sofia_student', 'Mochila Targus', 2, 'Se rompio a los 3 meses', 1),
    (7, '2024-01-16', 'diego_pro', 'Camara Web', 5, 'Imagen 4K perfecta', 1),
    (8, '2024-01-17', 'laura_office', 'Silla Ergonomica', 4, 'Comoda para largas jornadas', 1),
    (9, '2024-01-18', 'miguel_eng', 'Disco Duro Externo', 3, 'Un poco lento', 0),
    (10, '2024-01-19', 'carmen_photo', 'Memoria USB', 5, 'Rapida y confiable', 1)
]

cursor.executemany('''
INSERT OR REPLACE INTO reviews (id, fecha, usuario, producto, rating, review, verificado)
VALUES (?, ?, ?, ?, ?, ?, ?)
''', reviews_data)

conn.commit()
conn.close()

print("✅ Base de datos creada exitosamente en: data/source/reviews.db")
print(f"✅ Se insertaron {len(reviews_data)} reviews de ejemplo")