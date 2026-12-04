-- Esquema de la base de datos de "La tiendita de Doña Lupe" (SQLite)
CREATE TABLE IF NOT EXISTS usuarios (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario       TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS productos (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre     TEXT NOT NULL,
    precio     REAL NOT NULL CHECK (precio >= 0),
    existencia INTEGER NOT NULL CHECK (existencia >= 0),
    activo     INTEGER NOT NULL DEFAULT 1       -- 0 = "eliminado" (se conserva el historial)
);

CREATE TABLE IF NOT EXISTS clientes (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre   TEXT NOT NULL,
    telefono TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS ventas (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    fecha      TEXT NOT NULL,                    -- 'AAAA-MM-DD HH:MM:SS' hora de México
    total      REAL NOT NULL CHECK (total >= 0),
    cliente_id INTEGER REFERENCES clientes(id)   -- no nulo si la venta fue fiada
);

CREATE TABLE IF NOT EXISTS venta_items (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    venta_id        INTEGER NOT NULL REFERENCES ventas(id) ON DELETE CASCADE,
    producto_id     INTEGER NOT NULL REFERENCES productos(id),
    cantidad        INTEGER NOT NULL CHECK (cantidad > 0),
    precio_unitario REAL NOT NULL CHECK (precio_unitario >= 0)
);

CREATE TABLE IF NOT EXISTS movimientos_fiado (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    cliente_id INTEGER NOT NULL REFERENCES clientes(id),
    tipo       TEXT NOT NULL CHECK (tipo IN ('cargo', 'abono')),
    monto      REAL NOT NULL CHECK (monto > 0),
    concepto   TEXT NOT NULL DEFAULT '',
    fecha      TEXT NOT NULL,
    venta_id   INTEGER REFERENCES ventas(id)
);

-- Imprevisto del día 3 (versión reducida): proveedores y fecha de pago
CREATE TABLE IF NOT EXISTS proveedores (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre     TEXT NOT NULL,
    concepto   TEXT NOT NULL DEFAULT '',
    monto      REAL NOT NULL CHECK (monto >= 0),
    fecha_pago TEXT NOT NULL,                    -- 'AAAA-MM-DD'
    pagado     INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS config (
    clave TEXT PRIMARY KEY,
    valor TEXT NOT NULL
);
