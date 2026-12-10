# l10n_es_facturae_status

Adds the FACe status of the invoice (`l10n_es_facturae_status`, provided by
`l10n_es_facturae_face`) as a column of the customer invoice list, hidden by
default (`optional="hide"`), so each user can enable it from the column
selector.

## Odoo 18.0

In 16.0 the column was inserted after the `state` column of the invoice list.
Odoo 18.0 replaced the `payment_state` and `state` columns of that list by a
single `status_in_payment` column, so the FACe status is now inserted right
after `status_in_payment`, which keeps the column in the same place of the
list.

The module contains no Python code of its own: the field and its values belong
to `l10n_es_facturae_face`.
