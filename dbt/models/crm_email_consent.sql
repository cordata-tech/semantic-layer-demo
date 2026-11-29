-- Each customer's current email consent, from crm_consent_state, so that
-- other metrics can be split by it. A customer who never recorded an email
-- choice has no row, and counts as not consenting.
select c.customer_id, coalesce(s.granted, false) as email_consent
from {{ ref('crm_customers') }} c
left join {{ ref('crm_consent_state') }} s
    on s.customer_id = c.customer_id and s.channel = 'email'
