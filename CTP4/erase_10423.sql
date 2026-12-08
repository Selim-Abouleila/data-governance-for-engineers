-- CTP 4 - Exercise 4: Erase Customer 10423 (Camille Rousseau - accounts 10423 and 11233)
-- Student: Selim Abouleila
-- Request: DSAR-2026-014 (GDPR Article 17)
-- Runs inside ONE atomic transaction with an anonymised audit log (NO PII in log).

BEGIN;

CREATE SCHEMA IF NOT EXISTS governance;
CREATE TABLE IF NOT EXISTS governance.erasure_log (
    log_id         SERIAL PRIMARY KEY,
    request_id     TEXT NOT NULL,
    table_name     TEXT NOT NULL,
    action         TEXT NOT NULL,
    rows_affected  INT NOT NULL,
    legal_basis    TEXT NOT NULL,
    executed_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

DO $$
DECLARE
    v_rows INT;
    v_order_ids TEXT[];
    v_int_order_ids INT[];
BEGIN
    SELECT COALESCE(array_agg(order_id), ARRAY[]::TEXT[]),
           COALESCE(array_agg(order_id::INT), ARRAY[]::INT[])
    INTO v_order_ids, v_int_order_ids
    FROM raw.orders
    WHERE customer_id IN ('10423', '11233');

    -- 1. Marketing export: DELETE (no legal reason to keep after GDPR Art. 17 + Art. 21)
    DELETE FROM raw.marketing_campaign_export
    WHERE customer_id IN ('10423', '11233')
       OR lower(trim(email)) = 'camille.rousseau@orange.fr';
    GET DIAGNOSTICS v_rows = ROW_COUNT;
    INSERT INTO governance.erasure_log (request_id, table_name, action, rows_affected, legal_basis)
    VALUES ('DSAR-2026-014', 'raw.marketing_campaign_export', 'DELETE', v_rows, 'GDPR Art. 17 & Art. 21 (consent withdrawn)');

    -- 2. Support tickets: ANONYMISE free text and unlink customer_id (removes name, email, phone, address, birth date)
    UPDATE raw.support_tickets
    SET customer_id = 'ERASED',
        message = '[REDACTED - GDPR ART. 17]',
        agent_notes = '[REDACTED - GDPR ART. 17]'
    WHERE customer_id IN ('10423', '11233');
    GET DIAGNOSTICS v_rows = ROW_COUNT;
    INSERT INTO governance.erasure_log (request_id, table_name, action, rows_affected, legal_basis)
    VALUES ('DSAR-2026-014', 'raw.support_tickets', 'ANONYMISE', v_rows, 'GDPR Art. 17 (PII removed from free text; ticket count kept)');

    -- 3. Raw payments: ANONYMISE card_last4, KEEP amounts/dates (10-year French tax & accounting law)
    UPDATE raw.payments
    SET card_last4 = NULL
    WHERE order_id = ANY(v_order_ids);
    GET DIAGNOSTICS v_rows = ROW_COUNT;
    INSERT INTO governance.erasure_log (request_id, table_name, action, rows_affected, legal_basis)
    VALUES ('DSAR-2026-014', 'raw.payments', 'ANONYMISE_AND_KEEP_10Y', v_rows, 'French Commercial Code L123-22 (10-year invoice archive; card_last4 cleared)');

    -- 4. Raw orders: UNLINK customer_id, KEEP order amounts/dates (10-year accounting law)
    UPDATE raw.orders
    SET customer_id = 'ERASED'
    WHERE customer_id IN ('10423', '11233');
    GET DIAGNOSTICS v_rows = ROW_COUNT;
    INSERT INTO governance.erasure_log (request_id, table_name, action, rows_affected, legal_basis)
    VALUES ('DSAR-2026-014', 'raw.orders', 'ANONYMISE_AND_KEEP_10Y', v_rows, 'French Commercial Code L123-22 (10-year invoice archive; customer_id unlinked)');

    -- 5. Raw customers: DELETE both duplicate accounts (10423 and 11233)
    DELETE FROM raw.customers
    WHERE customer_id IN ('10423', '11233')
       OR lower(trim(email)) = 'camille.rousseau@orange.fr';
    GET DIAGNOSTICS v_rows = ROW_COUNT;
    INSERT INTO governance.erasure_log (request_id, table_name, action, rows_affected, legal_basis)
    VALUES ('DSAR-2026-014', 'raw.customers', 'DELETE', v_rows, 'GDPR Art. 17 (both accounts deleted)');

    -- 6. Analytics orders: UNLINK customer_id, KEEP amounts/dates for revenue history
    UPDATE analytics.orders
    SET customer_id = NULL
    WHERE customer_id IN (10423, 11233);
    GET DIAGNOSTICS v_rows = ROW_COUNT;
    INSERT INTO governance.erasure_log (request_id, table_name, action, rows_affected, legal_basis)
    VALUES ('DSAR-2026-014', 'analytics.orders', 'ANONYMISE_AND_KEEP_10Y', v_rows, 'French Commercial Code L123-22 & aggregate revenue accuracy');

    -- 7. Analytics customers: DELETE both accounts (automatically clears analyst/marketing/DS views)
    DELETE FROM analytics.customers
    WHERE customer_id IN (10423, 11233)
       OR lower(trim(email)) = 'camille.rousseau@orange.fr';
    GET DIAGNOSTICS v_rows = ROW_COUNT;
    INSERT INTO governance.erasure_log (request_id, table_name, action, rows_affected, legal_basis)
    VALUES ('DSAR-2026-014', 'analytics.customers', 'DELETE', v_rows, 'GDPR Art. 17 (derived analytics profile deleted)');
END $$;

COMMIT;
