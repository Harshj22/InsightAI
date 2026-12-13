
USE insightai;

CREATE TABLE IF NOT EXISTS customers (
    customer_id INT PRIMARY KEY,
    customer_name VARCHAR(100),
    age INT,
    gender VARCHAR(30),
    city VARCHAR(100),
    signup_date DATE,
    currency VARCHAR(10)
) ENGINE=InnoDB;


CREATE TABLE IF NOT EXISTS products (
    product_id INT PRIMARY KEY,
    product_name VARCHAR(100),
    category VARCHAR(50),
    monthly_price DECIMAL(10,2)
) ENGINE=InnoDB;


CREATE TABLE IF NOT EXISTS subscriptions (
    subscription_id INT PRIMARY KEY,
    customer_id INT,
    product_id INT,
    plan VARCHAR(50),
    start_date DATE,
    status VARCHAR(30),

    FOREIGN KEY (customer_id)
        REFERENCES customers(customer_id),

    FOREIGN KEY (product_id)
        REFERENCES products(product_id)
) ENGINE=InnoDB;


CREATE TABLE IF NOT EXISTS transactions (
    transaction_id INT PRIMARY KEY,
    customer_id INT,
    subscription_id INT,
    transaction_date DATE,
    amount DECIMAL(10,2),
    payment_status VARCHAR(30),
    payment_method VARCHAR(50),

    FOREIGN KEY (customer_id)
        REFERENCES customers(customer_id),

    FOREIGN KEY (subscription_id)
        REFERENCES subscriptions(subscription_id)
) ENGINE=InnoDB;


CREATE TABLE IF NOT EXISTS usage_logs (
    usage_id INT PRIMARY KEY,
    customer_id INT,
    usage_date DATE,
    feature_used VARCHAR(50),
    session_minutes INT,

    FOREIGN KEY (customer_id)
        REFERENCES customers(customer_id)
) ENGINE=InnoDB;


CREATE TABLE IF NOT EXISTS support_tickets (
    ticket_id INT PRIMARY KEY,
    customer_id INT,
    ticket_date DATE,
    issue_type VARCHAR(50),
    priority VARCHAR(30),
    status VARCHAR(30),
    resolution_hours DECIMAL(10,2),
    satisfaction_score TINYINT,

    FOREIGN KEY (customer_id)
        REFERENCES customers(customer_id)
) ENGINE=InnoDB;


CREATE INDEX idx_subscriptions_customer
ON subscriptions(customer_id);

CREATE INDEX idx_transactions_customer
ON transactions(customer_id);

CREATE INDEX idx_transactions_date
ON transactions(transaction_date);

CREATE INDEX idx_usage_customer
ON usage_logs(customer_id);

CREATE INDEX idx_support_customer
ON support_tickets(customer_id);
