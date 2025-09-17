-- BusiMap Rwanda Database Initialization Script
-- This script sets up the initial database structure and data

-- Enable PostGIS extension for location-based queries
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS postgis_topology;
CREATE EXTENSION IF NOT EXISTS fuzzystrmatch;
CREATE EXTENSION IF NOT EXISTS postgis_tiger_geocoder;

-- Create custom types for Rwanda administrative divisions
CREATE TYPE rwanda_province AS ENUM (
    'Kigali City', 'Eastern Province', 'Northern Province', 
    'Southern Province', 'Western Province'
);

CREATE TYPE user_type_enum AS ENUM (
    'customer', 'business_owner', 'admin', 'moderator'
);

CREATE TYPE business_status_enum AS ENUM (
    'pending', 'verified', 'suspended', 'rejected'
);

CREATE TYPE language_enum AS ENUM (
    'kinyarwanda', 'english', 'french'
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_spatial_location ON spatial_ref_sys USING GIST (auth_srid);

-- Insert Rwanda provinces data
INSERT INTO rwanda_provinces (name, code, center_latitude, center_longitude) VALUES
('Kigali City', 'KGL', -1.9441, 30.0619),
('Eastern Province', 'EST', -2.1, 30.8),
('Northern Province', 'NTH', -1.7, 29.8),
('Southern Province', 'STH', -2.6, 29.7),
('Western Province', 'WST', -2.3, 29.3)
ON CONFLICT (code) DO NOTHING;

-- Insert districts data (sample for Kigali)
INSERT INTO rwanda_districts (name, code, province_code, center_latitude, center_longitude) VALUES
('Nyarugenge', 'NYR', 'KGL', -1.9536, 30.0588),
('Gasabo', 'GSB', 'KGL', -1.9403, 30.1096),
('Kicukiro', 'KCK', 'KGL', -1.9691, 30.0844)
ON CONFLICT (code) DO NOTHING;

-- Insert business categories
INSERT INTO business_categories (name, description, icon, parent_id) VALUES
('Restaurants & Food', 'All types of food services', 'restaurant', NULL),
('Healthcare', 'Medical services and pharmacies', 'medical', NULL),
('Shopping', 'Retail stores and markets', 'shopping', NULL),
('Services', 'Professional and personal services', 'service', NULL),
('Entertainment', 'Recreation and entertainment venues', 'entertainment', NULL),
('Transportation', 'Transport and logistics services', 'transport', NULL),
('Education', 'Schools and educational services', 'education', NULL),
('Technology', 'IT and tech services', 'technology', NULL)
ON CONFLICT (name) DO NOTHING;

-- Create sample admin user (password should be changed in production)
INSERT INTO auth_user (
    username, email, first_name, last_name, 
    is_staff, is_active, is_superuser, date_joined
) VALUES (
    'admin', 'admin@busimap.rw', 'System', 'Administrator',
    true, true, true, NOW()
) ON CONFLICT (username) DO NOTHING;

-- Create function for updating timestamps
CREATE OR REPLACE FUNCTION update_modified_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create function for calculating distance between points
CREATE OR REPLACE FUNCTION calculate_distance_km(
    lat1 DOUBLE PRECISION, 
    lon1 DOUBLE PRECISION, 
    lat2 DOUBLE PRECISION, 
    lon2 DOUBLE PRECISION
) RETURNS DOUBLE PRECISION AS $$
BEGIN
    RETURN ST_Distance(
        ST_SetSRID(ST_MakePoint(lon1, lat1), 4326),
        ST_SetSRID(ST_MakePoint(lon2, lat2), 4326)
    ) / 1000.0; -- Convert meters to kilometers
END;
$$ LANGUAGE plpgsql;

-- Create function for full-text search
CREATE OR REPLACE FUNCTION search_businesses(
    search_term TEXT,
    user_lat DOUBLE PRECISION DEFAULT NULL,
    user_lng DOUBLE PRECISION DEFAULT NULL,
    max_distance_km DOUBLE PRECISION DEFAULT 50
) RETURNS TABLE (
    business_id UUID,
    name TEXT,
    description TEXT,
    distance_km DOUBLE PRECISION,
    relevance_score DOUBLE PRECISION
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        b.id as business_id,
        b.name,
        b.description,
        CASE 
            WHEN user_lat IS NOT NULL AND user_lng IS NOT NULL THEN
                calculate_distance_km(user_lat, user_lng, b.latitude, b.longitude)
            ELSE 0
        END as distance_km,
        ts_rank(
            to_tsvector('english', b.name || ' ' || COALESCE(b.description, '')),
            to_tsquery('english', search_term)
        ) as relevance_score
    FROM businesses b
    WHERE 
        b.status = 'verified'
        AND b.is_active = true
        AND (
            to_tsvector('english', b.name || ' ' || COALESCE(b.description, '')) 
            @@ to_tsquery('english', search_term)
        )
        AND (
            user_lat IS NULL OR user_lng IS NULL OR
            calculate_distance_km(user_lat, user_lng, b.latitude, b.longitude) <= max_distance_km
        )
    ORDER BY relevance_score DESC, distance_km ASC
    LIMIT 50;
END;
$$ LANGUAGE plpgsql;

-- Grant permissions
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO busimap_admin;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO busimap_admin;
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA public TO busimap_admin;
