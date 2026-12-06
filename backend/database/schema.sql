PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS departments (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL UNIQUE,
  description TEXT
);

CREATE TABLE IF NOT EXISTS doctors (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL,
  department_id INTEGER NOT NULL,
  average_consult_minutes REAL NOT NULL DEFAULT 12,
  is_active INTEGER NOT NULL DEFAULT 1,
  slug TEXT,
  photo_url TEXT,
  experience_years INTEGER NOT NULL DEFAULT 10,
  consultation_fee REAL NOT NULL DEFAULT 500,
  username TEXT,
  password TEXT,
  FOREIGN KEY (department_id) REFERENCES departments(id)
);

CREATE TABLE IF NOT EXISTS patients (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL,
  phone TEXT NOT NULL,
  age INTEGER,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS tokens (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  token_number TEXT NOT NULL,
  patient_id INTEGER NOT NULL,
  doctor_id INTEGER NOT NULL,
  source TEXT NOT NULL CHECK(source IN ('online', 'walk-in')),
  priority TEXT NOT NULL CHECK(priority IN ('emergency', 'senior', 'follow-up', 'normal')),
  status TEXT NOT NULL DEFAULT 'waiting' CHECK(status IN ('waiting', 'called', 'in_consultation', 'completed', 'skipped', 'cancelled', 'expired')),
  queue_order INTEGER NOT NULL,
  no_show_count INTEGER NOT NULL DEFAULT 0,
  symptoms TEXT,
  appointment_date TEXT,
  appointment_time TEXT,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  called_at TEXT,
  completed_at TEXT,
  UNIQUE(token_number, doctor_id),
  FOREIGN KEY (patient_id) REFERENCES patients(id),
  FOREIGN KEY (doctor_id) REFERENCES doctors(id)
);

CREATE TABLE IF NOT EXISTS doctor_events (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  doctor_id INTEGER NOT NULL,
  event_type TEXT NOT NULL CHECK(event_type IN ('delay', 'break')),
  minutes INTEGER NOT NULL CHECK(minutes > 0),
  starts_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  is_active INTEGER NOT NULL DEFAULT 1,
  note TEXT,
  FOREIGN KEY (doctor_id) REFERENCES doctors(id)
);

CREATE TABLE IF NOT EXISTS doctor_availability (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  doctor_id INTEGER NOT NULL,
  available_date TEXT NOT NULL,
  start_time TEXT NOT NULL,
  end_time TEXT NOT NULL,
  UNIQUE(doctor_id, available_date),
  FOREIGN KEY (doctor_id) REFERENCES doctors(id)
);

CREATE TABLE IF NOT EXISTS consult_logs (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  token_id INTEGER NOT NULL,
  doctor_id INTEGER NOT NULL,
  duration_minutes REAL NOT NULL,
  completed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (token_id) REFERENCES tokens(id),
  FOREIGN KEY (doctor_id) REFERENCES doctors(id)
);

CREATE INDEX IF NOT EXISTS idx_tokens_doctor_queue ON tokens(doctor_id, status, queue_order);
