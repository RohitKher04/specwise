-- ============================================================================
-- Spec Wise - Feature 1: Product Discovery & Catalog (Amisha)
-- Migration 002: Idempotent gadget seed data for local dev & integration
--
-- Deterministic UUIDs make it easy for Rohit to link sample prices & history.
-- ============================================================================

INSERT INTO public.categories (id, name, slug, description, image_url, display_order, is_active)
VALUES
    ('11111111-1111-1111-1111-111111111101', 'Smartphones', 'smartphones', 'Latest flagship and value smartphones with full hardware specs.', 'https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=800', 1, TRUE),
    ('11111111-1111-1111-1111-111111111102', 'Laptops', 'laptops', 'Ultrabooks, creator machines, and everyday laptops compared side by side.', 'https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=800', 2, TRUE),
ON CONFLICT (id) DO NOTHING;

INSERT INTO public.products (id, category_id, name, slug, brand, model_number, description, image_url, gallery_urls, is_featured, is_active)
VALUES
    (
        '22222222-2222-2222-2222-222222222201',
        '11111111-1111-1111-1111-111111111101',
        'Apple iPhone 16 Pro',
        'apple-iphone-16-pro',
        'Apple',
        'A3293',
        'Titanium smartphone powered by the A18 Pro chip with a 6.3-inch Super Retina XDR display and triple pro camera system.',
        'https://images.unsplash.com/photo-1695048133142-1a20484d2569?w=800',
        ARRAY['https://images.unsplash.com/photo-1695048133142-1a20484d2569?w=800'],
        TRUE,
        TRUE
    ),
    (
        '22222222-2222-2222-2222-222222222202',
        '11111111-1111-1111-1111-111111111101',
        'Samsung Galaxy S24 Ultra',
        'samsung-galaxy-s24-ultra',
        'Samsung',
        'SM-S928B',
        'Flagship Android phone featuring a 6.8-inch QHD+ AMOLED display, built-in S Pen, and 200MP quad telephoto camera.',
        'https://images.unsplash.com/photo-1610945415295-d9bbf067e59c?w=800',
        ARRAY['https://images.unsplash.com/photo-1610945415295-d9bbf067e59c?w=800'],
        TRUE,
        TRUE
    ),
    (
        '22222222-2222-2222-2222-222222222203',
        '11111111-1111-1111-1111-111111111101',
        'OnePlus 13',
        'oneplus-13',
        'OnePlus',
        'CPH2653',
        'High-value flagship with Snapdragon 8 Elite, 6000mAh battery, and fast wired and wireless charging.',
        'https://images.unsplash.com/photo-1598327105666-5b89351aff97?w=800',
        ARRAY['https://images.unsplash.com/photo-1598327105666-5b89351aff97?w=800'],
        FALSE,
        TRUE
    ),
    (
        '22222222-2222-2222-2222-222222222204',
        '11111111-1111-1111-1111-111111111102',
        'Apple MacBook Air 13-inch M3',
        'apple-macbook-air-13-m3',
        'Apple',
        'MRXN3HN/A',
        'Fanless ultraportable laptop with Apple M3 chip, all-day battery life, and Liquid Retina display.',
        'https://images.unsplash.com/photo-1517336714731-489689fd1ca8?w=800',
        ARRAY['https://images.unsplash.com/photo-1517336714731-489689fd1ca8?w=800'],
        TRUE,
        TRUE
    ),
    (
        '22222222-2222-2222-2222-222222222205',
        '11111111-1111-1111-1111-111111111102',
        'Dell XPS 13 9345',
        'dell-xps-13-9345',
        'Dell',
        'XPS9345',
        'Compact Windows ultrabook with Snapdragon X Elite processor, OLED touch option, and CNC aluminum chassis.',
        'https://images.unsplash.com/photo-1593642632823-8f785ba67e45?w=800',
        ARRAY['https://images.unsplash.com/photo-1593642632823-8f785ba67e45?w=800'],
        FALSE,
        TRUE
    ),
    (
        '22222222-2222-2222-2222-222222222206',
        '11111111-1111-1111-1111-111111111103',
        'Sony WH-1000XM5',
        'sony-wh-1000xm5',
        'Sony',
        'WH1000XM5/B',
        'Industry-leading wireless noise-canceling over-ear headphones with 30-hour battery life and multipoint Bluetooth.',
        'https://images.unsplash.com/photo-1546435770-a3e426bf472b?w=800',
        ARRAY['https://images.unsplash.com/photo-1546435770-a3e426bf472b?w=800'],
        TRUE,
        TRUE
    ),
    (
        '22222222-2222-2222-2222-222222222207',
        '11111111-1111-1111-1111-111111111104',
        'Apple iPad Air 11-inch M2',
        'apple-ipad-air-11-m2',
        'Apple',
        'MUWC3HN/A',
        'Versatile tablet with Apple M2 chip, Liquid Retina display, and Apple Pencil Pro support.',
        'https://images.unsplash.com/photo-1544244015-0df4b3ffc6b0?w=800',
        ARRAY['https://images.unsplash.com/photo-1544244015-0df4b3ffc6b0?w=800'],
        FALSE,
        TRUE
    ),
    (
        '22222222-2222-2222-2222-222222222208',
        '11111111-1111-1111-1111-111111111105',
        'Samsung Galaxy Watch 7',
        'samsung-galaxy-watch-7',
        'Samsung',
        'SM-L310',
        'Smartwatch with dual-frequency GPS, BioActive health sensor, and Wear OS.',
        'https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=800',
        ARRAY['https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=800'],
        FALSE,
        TRUE
    )
ON CONFLICT (id) DO NOTHING;

INSERT INTO public.product_specifications (product_id, spec_group, spec_key, spec_value, unit, display_order)
VALUES
    -- iPhone 16 Pro
    ('22222222-2222-2222-2222-222222222201', 'Display', 'Screen Size', '6.3', 'inches', 1),
    ('22222222-2222-2222-2222-222222222201', 'Display', 'Panel Type', 'Super Retina XDR OLED 120Hz', NULL, 2),
    ('22222222-2222-2222-2222-222222222201', 'Performance', 'Processor', 'Apple A18 Pro', NULL, 1),
    ('22222222-2222-2222-2222-222222222201', 'Memory', 'RAM', '8', 'GB', 1),
    ('22222222-2222-2222-2222-222222222201', 'Memory', 'Storage', '256', 'GB', 2),
    ('22222222-2222-2222-2222-222222222201', 'Battery', 'Capacity', '3582', 'mAh', 1),

    -- Galaxy S24 Ultra
    ('22222222-2222-2222-2222-222222222202', 'Display', 'Screen Size', '6.8', 'inches', 1),
    ('22222222-2222-2222-2222-222222222202', 'Display', 'Panel Type', 'Dynamic AMOLED 2X 120Hz', NULL, 2),
    ('22222222-2222-2222-2222-222222222202', 'Performance', 'Processor', 'Snapdragon 8 Gen 3', NULL, 1),
    ('22222222-2222-2222-2222-222222222202', 'Memory', 'RAM', '12', 'GB', 1),
    ('22222222-2222-2222-2222-222222222202', 'Memory', 'Storage', '256', 'GB', 2),
    ('22222222-2222-2222-2222-222222222202', 'Battery', 'Capacity', '5000', 'mAh', 1),

    -- OnePlus 13
    ('22222222-2222-2222-2222-222222222203', 'Display', 'Screen Size', '6.82', 'inches', 1),
    ('22222222-2222-2222-2222-222222222203', 'Performance', 'Processor', 'Snapdragon 8 Elite', NULL, 1),
    ('22222222-2222-2222-2222-222222222203', 'Memory', 'RAM', '12', 'GB', 1),
    ('22222222-2222-2222-2222-222222222203', 'Memory', 'Storage', '256', 'GB', 2),
    ('22222222-2222-2222-2222-222222222203', 'Battery', 'Capacity', '6000', 'mAh', 1),

    -- MacBook Air M3
    ('22222222-2222-2222-2222-222222222204', 'Display', 'Screen Size', '13.6', 'inches', 1),
    ('22222222-2222-2222-2222-222222222204', 'Performance', 'Processor', 'Apple M3 (8-core CPU)', NULL, 1),
    ('22222222-2222-2222-2222-222222222204', 'Memory', 'RAM', '16', 'GB', 1),
    ('22222222-2222-2222-2222-222222222204', 'Memory', 'Storage', '512', 'GB SSD', 2),
    ('22222222-2222-2222-2222-222222222204', 'Battery', 'Battery Life', '18', 'hours', 1),

    -- Dell XPS 13 9345
    ('22222222-2222-2222-2222-222222222205', 'Display', 'Screen Size', '13.4', 'inches', 1),
    ('22222222-2222-2222-2222-222222222205', 'Performance', 'Processor', 'Snapdragon X Elite', NULL, 1),
    ('22222222-2222-2222-2222-222222222205', 'Memory', 'RAM', '16', 'GB', 1),
    ('22222222-2222-2222-2222-222222222205', 'Memory', 'Storage', '512', 'GB SSD', 2),

    -- Sony WH-1000XM5
    ('22222222-2222-2222-2222-222222222206', 'Audio', 'Driver Size', '30', 'mm', 1),
    ('22222222-2222-2222-2222-222222222206', 'Audio', 'Active Noise Cancellation', 'Yes', NULL, 2),
    ('22222222-2222-2222-2222-222222222206', 'Battery', 'Battery Life', '30', 'hours', 1),
    ('22222222-2222-2222-2222-222222222206', 'Connectivity', 'Bluetooth', '5.2', NULL, 1),

    -- iPad Air M2
    ('22222222-2222-2222-2222-222222222207', 'Display', 'Screen Size', '11', 'inches', 1),
    ('22222222-2222-2222-2222-222222222207', 'Performance', 'Processor', 'Apple M2', NULL, 1),
    ('22222222-2222-2222-2222-222222222207', 'Memory', 'Storage', '128', 'GB', 1),

    -- Galaxy Watch 7
    ('22222222-2222-2222-2222-222222222208', 'Display', 'Case Size', '44', 'mm', 1),
    ('22222222-2222-2222-2222-222222222208', 'Battery', 'Battery Life', '40', 'hours', 1),
    ('22222222-2222-2222-2222-222222222208', 'Sensors', 'GPS', 'Dual-frequency L1+L5', NULL, 1)
ON CONFLICT (product_id, spec_group, spec_key) DO NOTHING;
