
PRAGMA foreign_keys = ON;

-- Countries and territories
CREATE TABLE IF NOT EXISTS countries (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    iso_code TEXT UNIQUE,
    region TEXT,
    notes TEXT
);

-- Intelligence sources
CREATE TABLE IF NOT EXISTS sources (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    publisher TEXT,
    url TEXT NOT NULL UNIQUE,
    source_type TEXT,
    published_date TEXT,
    accessed_date TEXT,
    notes TEXT
);

-- Companies and organisations
CREATE TABLE IF NOT EXISTS companies (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    country_id INTEGER,
    company_type TEXT,
    website TEXT,
    description TEXT,
    source_id INTEGER,
    FOREIGN KEY (country_id) REFERENCES countries(id),
    FOREIGN KEY (source_id) REFERENCES sources(id)
);

-- Strategic supply chain assets
CREATE TABLE IF NOT EXISTS assets (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    asset_type TEXT NOT NULL,
    country_id INTEGER NOT NULL,
    location TEXT,
    latitude REAL CHECK (latitude BETWEEN -90 AND 90),
    longitude REAL CHECK (longitude BETWEEN -180 AND 180),
    operational_status TEXT DEFAULT 'unknown',
    description TEXT,
    source_id INTEGER,
    verification_status TEXT NOT NULL DEFAULT 'unverified'
        CHECK (verification_status IN (
            'unverified', 'verified', 'disputed'
        )),
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (country_id) REFERENCES countries(id),
    FOREIGN KEY (source_id) REFERENCES sources(id),
    UNIQUE (name, country_id, asset_type)
);

-- Asset operators
CREATE TABLE IF NOT EXISTS asset_operators (
    id INTEGER PRIMARY KEY,
    asset_id INTEGER NOT NULL,
    company_id INTEGER NOT NULL,
    start_date TEXT,
    end_date TEXT,
    source_id INTEGER,
    FOREIGN KEY (asset_id) REFERENCES assets(id),
    FOREIGN KEY (company_id) REFERENCES companies(id),
    FOREIGN KEY (source_id) REFERENCES sources(id)
);

-- Supply chain connections
CREATE TABLE IF NOT EXISTS asset_relationships (
    id INTEGER PRIMARY KEY,
    from_asset_id INTEGER NOT NULL,
    to_asset_id INTEGER NOT NULL,
    relationship_type TEXT NOT NULL,
    material TEXT,
    transport_mode TEXT,
    description TEXT,
    source_id INTEGER,
    CHECK (from_asset_id != to_asset_id),
    FOREIGN KEY (from_asset_id) REFERENCES assets(id),
    FOREIGN KEY (to_asset_id) REFERENCES assets(id),
    FOREIGN KEY (source_id) REFERENCES sources(id)
);

-- Historical measurements and observations
CREATE TABLE IF NOT EXISTS observations (
    id INTEGER PRIMARY KEY,
    asset_id INTEGER NOT NULL,
    metric TEXT NOT NULL,
    value REAL NOT NULL,
    unit TEXT NOT NULL,
    material TEXT,
    period_start TEXT,
    period_end TEXT,
    source_id INTEGER NOT NULL,
    verification_status TEXT NOT NULL DEFAULT 'unverified'
        CHECK (verification_status IN (
            'unverified', 'verified', 'disputed'
        )),
    notes TEXT,
    FOREIGN KEY (asset_id) REFERENCES assets(id),
    FOREIGN KEY (source_id) REFERENCES sources(id)
);

-- Database indexes
CREATE INDEX IF NOT EXISTS idx_assets_country
ON assets(country_id);

CREATE INDEX IF NOT EXISTS idx_assets_type
ON assets(asset_type);

CREATE INDEX IF NOT EXISTS idx_observations_asset
ON observations(asset_id);

CREATE INDEX IF NOT EXISTS idx_relationships_from
ON asset_relationships(from_asset_id);

CREATE INDEX IF NOT EXISTS idx_relationships_to
ON asset_relationships(to_asset_id);
