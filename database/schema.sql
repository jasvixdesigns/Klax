CREATE TABLE IF NOT EXISTS enquiries (
    reference TEXT PRIMARY KEY NOT NULL,
    created_at TEXT NOT NULL,
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    phone TEXT NOT NULL,
    state TEXT NOT NULL,
    city TEXT NOT NULL,
    collection TEXT NOT NULL CHECK (collection IN ('Tesela','Selaasa','Both collections')),
    sheet_code TEXT NOT NULL DEFAULT '',
    message TEXT NOT NULL CHECK (length(message) <= 600)
);
CREATE TABLE IF NOT EXISTS subscriptions (
    email TEXT PRIMARY KEY NOT NULL,
    created_at TEXT NOT NULL
);
