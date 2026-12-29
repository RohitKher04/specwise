-- ============================================================================
-- Spec Wise - Catalog Seed (Amisha)
-- Idempotent seed data aligned with 001_catalog_schema.sql
-- ============================================================================

INSERT INTO public.categories (id, name, slug, description, is_active)
VALUES
    ('11111111-1111-1111-1111-111111111101', 'Smartphones', 'smartphones', 'Latest flagship and value smartphones.', TRUE),
    ('11111111-1111-1111-1111-111111111102', 'Laptops', 'laptops', 'Ultrabooks, creator machines, and everyday laptops.', TRUE),
    ('11111111-1111-1111-1111-111111111104', 'Tablets', 'tablets', 'Tablets for productivity, sketching, reading, and media.', TRUE),
    ('11111111-1111-1111-1111-111111111105', 'Smartwatches', 'smartwatches', 'Fitness trackers and smartwatches.', TRUE)
ON CONFLICT (id) DO NOTHING;

INSERT INTO public.products (id, category_id, name, slug, brand, description, image_url, is_active)
VALUES
    (
        '22222222-2222-2222-2222-222222222201',
        '11111111-1111-1111-1111-111111111101',
        'Apple iPhone 16 Pro',
        'apple-iphone-16-pro',
        'Apple',
        'Titanium smartphone powered by the A18 Pro chip with a 6.3-inch Super Retina XDR display and triple pro camera system.',
        'https://images.unsplash.com/photo-1695048133142-1a20484d2569?w=800',
        TRUE
    ),
    (
        '22222222-2222-2222-2222-222222222202',
        '11111111-1111-1111-1111-111111111101',
        'Samsung Galaxy S24 Ultra',
        'samsung-galaxy-s24-ultra',
        'Samsung',
        'Flagship Android phone featuring a 6.8-inch QHD+ AMOLED display, built-in S Pen, and 200MP quad telephoto camera.',
        'https://images.unsplash.com/photo-1610945415295-d9bbf067e59c?w=800',
        TRUE
    ),
    (
        '22222222-2222-2222-2222-222222222203',
        '11111111-1111-1111-1111-111111111101',
        'OnePlus 13',
        'oneplus-13',
        'OnePlus',
        'High-value flagship with Snapdragon 8 Elite, 6000mAh battery, and fast wired and wireless charging.',
        'https://images.unsplash.com/photo-1598327105666-5b89351aff97?w=800',
        TRUE
    ),
    (
        '22222222-2222-2222-2222-222222222204',
        '11111111-1111-1111-1111-111111111102',
        'Apple MacBook Air 13-inch M3',
        'apple-macbook-air-13-m3',
        'Apple',
        'Fanless ultraportable laptop with Apple M3 chip, all-day battery life, and Liquid Retina display.',
        'https://images.unsplash.com/photo-1517336714731-489689fd1ca8?w=800',
        TRUE
    ),
    (
        '22222222-2222-2222-2222-222222222205',
        '11111111-1111-1111-1111-111111111102',
        'Dell XPS 13 9345',
        'dell-xps-13-9345',
        'Dell',
        'Compact Windows ultrabook with Snapdragon X Elite processor, OLED touch option, and CNC aluminum chassis.',
        'https://images.unsplash.com/photo-1593642632823-8f785ba67e45?w=800',
        TRUE
    ),
    (
        '22222222-2222-2222-2222-222222222207',
        '11111111-1111-1111-1111-111111111104',
        'Apple iPad Air 11-inch M2',
        'apple-ipad-air-11-m2',
        'Apple',
        'Versatile tablet with Apple M2 chip, Liquid Retina display, and Apple Pencil Pro support.',
        'https://images.unsplash.com/photo-1544244015-0df4b3ffc6b0?w=800',
        TRUE
    ),
    (
        '22222222-2222-2222-2222-222222222208',
        '11111111-1111-1111-1111-111111111105',
        'Samsung Galaxy Watch 7',
        'samsung-galaxy-watch-7',
        'Samsung',
        'Smartwatch with dual-frequency GPS, BioActive health sensor, and Wear OS.',
        'https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=800',
        TRUE
    )
ON CONFLICT (id) DO NOTHING;
