-- Q1: Revenue by Plan

SELECT
    p.plan_name,
    SUM(r.amount_inr) AS total_revenue,
    ROUND(AVG(r.amount_inr), 2) AS average_recharge,
    COUNT(DISTINCT s.subscriber_id) AS subscriber_count
FROM recharges AS r
JOIN subscribers AS s
    ON r.subscriber_id = s.subscriber_id
JOIN plans AS p
    ON s.plan_id = p.plan_id
WHERE r.status = 'success'
GROUP BY p.plan_name
ORDER BY total_revenue DESC;

-- Q2: Subscribers With No Successful Recharge

SELECT
    s.subscriber_id,
    s.city,
    s.plan_id,
    s.tenure_months
FROM subscribers AS s
LEFT JOIN recharges AS r
    ON s.subscriber_id = r.subscriber_id
    AND r.status = 'success'
WHERE r.recharge_id IS NULL
ORDER BY s.subscriber_id;

-- Q3: Subscriber Ranking Within Each City

WITH subscriber_revenue AS (
    SELECT
        s.subscriber_id,
        s.city,
        SUM(r.amount_inr) AS total_revenue
    FROM subscribers AS s
    JOIN recharges AS r
        ON s.subscriber_id = r.subscriber_id
    WHERE r.status = 'success'
    GROUP BY s.subscriber_id, s.city
)

SELECT
    subscriber_id,
    city,
    total_revenue,

    RANK() OVER (
        PARTITION BY city
        ORDER BY total_revenue DESC
    ) AS revenue_rank,

    DENSE_RANK() OVER (
        PARTITION BY city
        ORDER BY total_revenue DESC
    ) AS dense_rank,

    ROW_NUMBER() OVER (
        PARTITION BY city
        ORDER BY total_revenue DESC, subscriber_id
    ) AS row_number

FROM subscriber_revenue
ORDER BY city, revenue_rank, subscriber_id;

-- Q4: Running Total of Successful Recharges

SELECT
    subscriber_id,
    recharge_id,
    recharge_date,
    amount_inr,

    SUM(amount_inr) OVER (
        PARTITION BY subscriber_id
        ORDER BY recharge_date, recharge_id
        ROWS BETWEEN UNBOUNDED PRECEDING
        AND CURRENT ROW
    ) AS running_total

FROM recharges
WHERE subscriber_id = 'TP00010'
    AND status = 'success'
ORDER BY recharge_date, recharge_id;