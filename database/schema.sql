CREATE TABLE IF NOT EXISTS users (
    user_id       BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    email         VARCHAR(255) NOT NULL UNIQUE,
    password_hash TEXT,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS cryptocurrencies (
    coin_id    VARCHAR(100) PRIMARY KEY,
    symbol     VARCHAR(30)  NOT NULL,
    name       VARCHAR(150) NOT NULL,
    image_url  TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS exchange_rates (
    rate_date      DATE          NOT NULL,
    base_currency  CHAR(3)       NOT NULL,
    quote_currency CHAR(3)       NOT NULL,
    rate           NUMERIC(18,6) NOT NULL CHECK (rate > 0),
    source         VARCHAR(50)   NOT NULL,
    fetched_at     TIMESTAMPTZ   NOT NULL DEFAULT now(),
    PRIMARY KEY (rate_date, base_currency, quote_currency, source)
);

CREATE TABLE IF NOT EXISTS market_snapshots (
    snapshot_id       BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    coin_id           VARCHAR(100) NOT NULL REFERENCES cryptocurrencies(coin_id),
    price_usd         NUMERIC(28,10) NOT NULL CHECK (price_usd > 0),
    price_inr         NUMERIC(28,10) CHECK (price_inr > 0),
    inr_is_converted  BOOLEAN NOT NULL DEFAULT FALSE,
    usd_inr_rate      NUMERIC(18,6) CHECK (usd_inr_rate > 0),
    rate_date         DATE,
    market_cap_usd    NUMERIC(28,2) CHECK (market_cap_usd >= 0),
    volume_usd        NUMERIC(28,2) CHECK (volume_usd >= 0),
    change_24h_pct    NUMERIC(14,6),
    change_7d_pct     NUMERIC(14,6),
    market_cap_rank   INTEGER CHECK (market_cap_rank > 0),
    source_updated_at TIMESTAMPTZ NOT NULL,
    fetched_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (coin_id, source_updated_at)
);

CREATE TABLE IF NOT EXISTS historical_prices (
    coin_id        VARCHAR(100) NOT NULL REFERENCES cryptocurrencies(coin_id),
    price_date     DATE NOT NULL,
    price_usd      NUMERIC(28,10) NOT NULL CHECK (price_usd > 0),
    market_cap_usd NUMERIC(28,2) CHECK (market_cap_usd >= 0),
    volume_usd     NUMERIC(28,2) CHECK (volume_usd >= 0),
    fetched_at     TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (coin_id, price_date)
);

CREATE TABLE IF NOT EXISTS portfolio (
    portfolio_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id      BIGINT NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    name         VARCHAR(100) NOT NULL,
    created_at   TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (user_id, name)
);

CREATE TABLE IF NOT EXISTS portfolio_transactions (
    transaction_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    portfolio_id   BIGINT NOT NULL REFERENCES portfolio(portfolio_id) ON DELETE CASCADE,
    coin_id        VARCHAR(100) NOT NULL REFERENCES cryptocurrencies(coin_id),
    quantity       NUMERIC(28,10) NOT NULL CHECK (quantity > 0),
    purchase_price NUMERIC(28,10) NOT NULL CHECK (purchase_price > 0),
    currency       CHAR(3) NOT NULL CHECK (currency IN ('USD', 'INR')),
    fee            NUMERIC(28,10) NOT NULL DEFAULT 0 CHECK (fee >= 0),
    purchase_date  DATE NOT NULL,
    created_at     TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS data_quality_logs (
    log_id     BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    coin_id    VARCHAR(100),
    issue_type VARCHAR(50) NOT NULL,
    details    TEXT NOT NULL,
    logged_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_snapshots_coin_time
    ON market_snapshots (coin_id, fetched_at DESC);
CREATE INDEX IF NOT EXISTS idx_history_date
    ON historical_prices (price_date);
CREATE INDEX IF NOT EXISTS idx_transactions_portfolio
    ON portfolio_transactions (portfolio_id);

-- One local user until login is added
INSERT INTO users (email) VALUES ('local@cryptovision.dev')
ON CONFLICT (email) DO NOTHING;

INSERT INTO portfolio (user_id, name)
SELECT user_id, 'My Portfolio' FROM users WHERE email = 'local@cryptovision.dev'
ON CONFLICT (user_id, name) DO NOTHING;