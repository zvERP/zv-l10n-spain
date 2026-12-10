from odoo import Command
from odoo.tests import TransactionCase


class TestVerifactuChecksCommon(TransactionCase):
    """Local fixtures for the VERI*FACTU checks.

    ``l10n_es_verifactu_oca`` ships the same kind of fixtures in its own
    ``tests.common`` module, but importing another addon's test package drags in
    ``odoo_test_helper`` (through the ``l10n_es_aeat`` test modules), which is a
    test-only dependency that is not declared by this addon. The fixtures needed
    here are therefore built locally.
    """

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company = cls.env["res.company"].create(
            {"name": "Spanish test company", "currency_id": cls.env.ref("base.EUR").id}
        )
        cls.env.ref("base.group_multi_company").write(
            {"users": [Command.link(cls.env.uid)]}
        )
        cls.env.user.write(
            {
                "company_ids": [Command.link(cls.company.id)],
                "company_id": cls.company.id,
            }
        )
        cls.env["account.chart.template"]._load(
            template_code="es_pymes", company=cls.company, install_demo=False
        )
        cls.env = cls.env(
            context=dict(
                cls.env.context,
                allowed_company_ids=[cls.company.id],
                company_id=cls.company.id,
            )
        )
        cls.verifactu_developer = cls.env["verifactu.developer"].create(
            {
                "name": "Odoo Developer",
                "vat": "A12345674",
                "sif_name": "odoo",
                "version": "1.0",
            }
        )
        cls.verifactu_chaining = cls.env["verifactu.chaining"].create(
            {"name": "VERI*FACTU Chaining", "sif_id": "11", "installation_number": 1}
        )
        cls.company.write(
            {
                "verifactu_enabled": True,
                "verifactu_test": True,
                "vat": "G87846952",
                "country_id": cls.env.ref("base.es").id,
                "tax_agency_id": cls.env.ref("l10n_es_aeat.aeat_tax_agency_spain").id,
                "verifactu_developer_id": cls.verifactu_developer.id,
                "verifactu_chaining_id": cls.verifactu_chaining.id,
            }
        )
        cls.partner = cls.env["res.partner"].create(
            {
                "name": "Test partner",
                "vat": "89890001K",
                "country_id": cls.env.ref("base.es").id,
            }
        )
        cls.product = cls.env["product.product"].create({"name": "Test product"})
        cls.account_revenue = cls.env.ref(
            f"account.{cls.company.id}_account_common_7000"
        )
        cls.invoice = cls.env["account.move"].create(
            {
                "company_id": cls.company.id,
                "partner_id": cls.partner.id,
                "invoice_date": "2026-01-01",
                "move_type": "out_invoice",
                "invoice_line_ids": [
                    Command.create(
                        {
                            "product_id": cls.product.id,
                            "account_id": cls.account_revenue.id,
                            "name": "Test line",
                            "price_unit": 100,
                            "quantity": 1,
                        }
                    )
                ],
            }
        )
