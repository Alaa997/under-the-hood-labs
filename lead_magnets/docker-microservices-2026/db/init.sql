CREATE TABLE IF NOT EXISTS products (
    id SERIAL PRIMARY KEY,
    sku VARCHAR(40) UNIQUE NOT NULL,
    name VARCHAR(120) NOT NULL,
    category VARCHAR(60) NOT NULL,
    price_cents INT NOT NULL,
    tags TEXT[] NOT NULL DEFAULT '{}'
);

CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(160) UNIQUE NOT NULL,
    display_name VARCHAR(100) NOT NULL,
    tier VARCHAR(30) NOT NULL DEFAULT 'standard',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

INSERT INTO products (sku, name, category, price_cents, tags) VALUES
  ('KEY-01', 'Split Mechanical Keyboard', 'desk', 18900, ARRAY['keyboard', 'ergonomic', 'usb-c', 'developer']),
  ('MAT-02', 'Wool Desk Mat XL', 'desk', 4900, ARRAY['keyboard', 'ergonomic', 'desk', 'minimalist']),
  ('HUB-03', 'Thunderbolt 4 Dock', 'accessories', 14900, ARRAY['usb-c', 'laptop', 'developer', 'power']),
  ('MON-04', '27" 4K IPS Developer Monitor', 'display', 42900, ARRAY['display', 'usb-c', 'ergonomic', 'developer']),
  ('ARM-05', 'Gas-Spring Monitor Arm', 'desk', 8900, ARRAY['display', 'ergonomic', 'desk']),
  ('CAM-06', '4K Low-Light Webcam', 'audio-video', 12900, ARRAY['streaming', 'usb-c', 'developer'])
ON CONFLICT (sku) DO NOTHING;

INSERT INTO users (email, display_name, tier) VALUES
  ('alex@smartstore.dev', 'Alex Rivera', 'pro'),
  ('samira@smartstore.dev', 'Samira Chen', 'standard')
ON CONFLICT (email) DO NOTHING;
