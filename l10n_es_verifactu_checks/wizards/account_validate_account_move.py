from odoo import models

from odoo.addons.l10n_es_verifactu_checks.models.account_move import (
    VerifactuValidationError,
)


class ValidateAccountMove(models.TransientModel):
    _inherit = "validate.account.move"

    def validate_move(self):
        # Since 18.0 the wizard holds the moves to post in ``move_ids``, filled
        # by ``default_get`` from the context of the caller.
        if self.env.context.get("active_model") not in (
            "account.move",
            "account.journal",
        ):
            return super().validate_move()
        moves = self.move_ids.filtered("line_ids")
        try:
            moves._raise_verifactu_errors(moves._verifactu_preflight_errors())
            with self.env.cr.savepoint():
                return super().validate_move()
        except VerifactuValidationError as error:
            action = moves._open_verifactu_warning(error)
            action["context"].update(
                {
                    "verifactu_post_directly": True,
                    "verifactu_force_post": self.force_post,
                }
            )
            return action
