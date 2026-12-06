
-- Enable vector extension in the application database
CREATE EXTENSION IF NOT EXISTS vector;

-- Create a separate database for Phoenix
CREATE DATABASE phoenix;

-- Customers
CREATE TABLE customers (
    id SERIAL PRIMARY KEY,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    email VARCHAR(255) UNIQUE,
    phone VARCHAR(50),
    address TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Employees
CREATE TABLE employees (
    id SERIAL PRIMARY KEY,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    email VARCHAR(255) UNIQUE,
    role VARCHAR(100),
    hire_date DATE
);

-- Orders
CREATE TABLE orders (
    id SERIAL PRIMARY KEY,
    customer_id INT REFERENCES customers(id),
    employee_id INT REFERENCES employees(id),
    order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(50),
    total_amount DECIMAL(10, 2)
);

-- Payments
CREATE TABLE payments (
    id SERIAL PRIMARY KEY,
    order_id INT REFERENCES orders(id),
    payment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    amount DECIMAL(10, 2),
    method VARCHAR(50)
);

-- Refunds
CREATE TABLE refunds (
    id SERIAL PRIMARY KEY,
    payment_id INT REFERENCES payments(id),
    refund_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    amount DECIMAL(10, 2),
    reason TEXT
);

-- Support Tickets
CREATE TABLE tickets (
    id SERIAL PRIMARY KEY,
    customer_id INT REFERENCES customers(id),
    employee_id INT REFERENCES employees(id),
    subject VARCHAR(255),
    description TEXT,
    status VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);


CREATE TABLE IF NOT EXISTS doc_chunks (
    id            BIGSERIAL PRIMARY KEY,
    source_file   TEXT NOT NULL,
    -- chunk_text    TEXT NOT NULL,             -- what the LLM sees
    embed_text    TEXT NOT NULL,             -- what was embedded (often identical)
    embedding     vector(384) NOT NULL,      -- MiniLM-L12-v2 = 384 dims
    headings      TEXT[],                    -- heading path, e.g. {'4','4.2'}
    page_numbers  INT[],                     -- provenance from doc_items
    element_kinds TEXT[],                    -- ['paragraph','table',...]
    created_at    TIMESTAMPTZ DEFAULT now(),
    chunk_hash    VARCHAR(64),
    search_vector TSVECTOR
    GENERATED ALWAYS AS (
        to_tsvector('english', embed_text)
    ) STORED
);

-- Vector index for fast similarity search
CREATE INDEX ON doc_chunks USING hnsw (embedding vector_cosine_ops);

CREATE INDEX idx_search_vector ON public.doc_chunks USING GIN(search_vector);