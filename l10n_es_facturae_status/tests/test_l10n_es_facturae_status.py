# Copyright 2026
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from lxml import etree

from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestFacturaeStatusList(TransactionCase):
    """The FACe status is shown as a column of the customer invoice list."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.move_model = cls.env["account.move"]
        cls.out_invoice_view = cls.env.ref("account.view_out_invoice_tree")

    def _get_list_fields(self):
        arch = self.move_model.get_view(self.out_invoice_view.id, "list")["arch"]
        return etree.fromstring(arch).xpath("//field[@name]")

    def test_facturae_status_field_exists(self):
        field = self.move_model._fields.get("l10n_es_facturae_status")
        self.assertTrue(field, "l10n_es_facturae_face must provide the field")
        self.assertEqual(field.type, "selection")

    def test_facturae_status_column_in_customer_invoice_list(self):
        nodes = [
            node
            for node in self._get_list_fields()
            if node.get("name") == "l10n_es_facturae_status"
        ]
        self.assertEqual(len(nodes), 1)
        node = nodes[0]
        self.assertEqual(node.get("widget"), "selection")
        self.assertEqual(node.get("optional"), "hide")

    def test_facturae_status_column_after_invoice_status(self):
        names = [node.get("name") for node in self._get_list_fields()]
        self.assertIn("status_in_payment", names)
        self.assertEqual(
            names.index("l10n_es_facturae_status"),
            names.index("status_in_payment") + 1,
        )
