-- Initialize FastTrack database with PostGIS

-- Enable PostGIS extension
CREATE EXTENSION IF NOT EXISTS postgis;

-- Create spatial index function
CREATE OR REPLACE FUNCTION create_spatial_indexes() RETURNS void AS $$
BEGIN
    -- Spatial indexes will be created by Alembic migrations
    RAISE NOTICE 'PostGIS extension enabled. Spatial indexes will be created via migrations.';
END;
$$ LANGUAGE plpgsql;

-- Execute initialization
SELECT create_spatial_indexes();
