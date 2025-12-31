CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    content TEXT NOT NULL,
    message_type TEXT NOT NULL CHECK(message_type IN ('sms', 'email')),
    prediction TEXT NOT NULL CHECK(prediction IN ('spam', 'ham')),
    confidence REAL NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS feedback (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    message_id INTEGER,
    user_feedback TEXT CHECK(user_feedback IN ('correct', 'incorrect')),
    corrected_label TEXT CHECK(corrected_label IN ('spam', 'ham')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (message_id) REFERENCES messages (id)
);