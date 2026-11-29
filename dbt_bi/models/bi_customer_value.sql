-- Marketing's view of each customer: total invoiced, number of orders, and the
-- two segments marketing defines for itself. "High value" is at least 500 EUR
-- invoiced and "active" at least three invoiced orders; neither definition has
-- been agreed with finance.
select c.customer_id, c.joined_on,
       coalesce(sum(i.amount_eur), 0) as spend_eur,
       count(i.order_id) as orders,
       case when coalesce(sum(i.amount_eur), 0) >= 500 then 'high' else 'standard' end as spend_band,
       count(i.order_id) >= 3 as is_active,
       coalesce(bool_or(e.email_consent), false) as email_reachable
from {{ source('analytics', 'crm_customers') }} c
left join {{ source('analytics', 'billing_invoices') }} i on i.customer_id = c.customer_id
left join {{ source('analytics', 'crm_email_consent') }} e on e.customer_id = c.customer_id
group by c.customer_id, c.joined_on
