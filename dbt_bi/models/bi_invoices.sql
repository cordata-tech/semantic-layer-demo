-- Invoiced orders, as the BI tool reads them from the curated billing model.
select order_id, customer_id, amount_eur, ordered_on
from {{ source('analytics', 'billing_invoices') }}
