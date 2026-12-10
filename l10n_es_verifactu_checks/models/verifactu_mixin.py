from lxml import etree

from odoo import api, models
from odoo.tools.misc import file_path


VERIFACTU_SCHEMA_NS = "https://www2.agenciatributaria.gob.es/static_files/common/internet/dep/aplicaciones/es/aeat/tike/cont/ws/SuministroInformacion.xsd"

VERIFACTU_SCHEMA_FILE = "SuministroInformacion.xsd"
VERIFACTU_LIST_WRAPPERS = frozenset(
    {"Destinatarios", "FacturasRectificadas", "FacturasSustituidas"}
)
XSD_NS = "{http://www.w3.org/2001/XMLSchema}"


class VerifactuMixin(models.AbstractModel):
    _inherit = "verifactu.mixin"

    @api.model
    def _get_verifactu_schema_tree(self):
        """Load a fresh official schema tree with networking disabled."""
        parser = etree.XMLParser(no_network=True)
        return etree.parse(
            file_path("l10n_es_verifactu_checks/data/%s" % VERIFACTU_SCHEMA_FILE),
            parser,
        )

    @api.model
    def _get_verifactu_schema_orders(self, tree):
        """Return the child order that the schema imposes on each element.

        The registration is built as a Python dictionary, whose order is an
        implementation detail of the code generating it, while the AEAT schema
        is a sequence: the payload has to be rendered in schema order before
        validating it.
        """
        root = tree.getroot()
        complex_types = {
            complex_type.get("name"): complex_type
            for complex_type in root.iter("%scomplexType" % XSD_NS)
            if complex_type.get("name")
        }
        orders = {}
        for element in root.iter("%selement" % XSD_NS):
            name = element.get("name")
            if not name or name in orders:
                continue
            type_name = (element.get("type") or "").split(":")[-1]
            complex_type = complex_types.get(type_name)
            if complex_type is None:
                complex_type = element.find("%scomplexType" % XSD_NS)
            if complex_type is None:
                continue
            orders[name] = self._verifactu_schema_type_order(complex_type)
        return orders

    @api.model
    def _verifactu_schema_type_order(self, complex_type):
        """Collect the child element names of a complex type, in order."""
        order = []
        pending = list(complex_type)
        while pending:
            node = pending.pop(0)
            tag = node.tag
            if tag == "%selement" % XSD_NS:
                if node.get("name"):
                    order.append(node.get("name"))
                # Use the anonymous type of the child, not its own children.
                continue
            if tag in ("%scomplexType" % XSD_NS, "%scomplexContent" % XSD_NS):
                continue
            pending = list(node) + pending
        return order

    @api.model
    def _verifactu_ordered_keys(self, values, order):
        """Schema order first, then any extra key in the payload order."""
        return [key for key in order if key in values] + [
            key for key in values if key not in order
        ]

    @api.model
    def _verifactu_render_element(self, parent, tag, value, orders):
        if value is None or value is False:
            return
        qualified_tag = "{%s}%s" % (VERIFACTU_SCHEMA_NS, tag)
        if isinstance(value, list):
            if tag in VERIFACTU_LIST_WRAPPERS:
                wrapper = etree.SubElement(parent, qualified_tag)
                for item in value:
                    for key, sub_value in item.items():
                        self._verifactu_render_element(wrapper, key, sub_value, orders)
                return
            for item in value:
                self._verifactu_render_element(parent, tag, item, orders)
            return
        element = etree.SubElement(parent, qualified_tag)
        if isinstance(value, dict):
            for key in self._verifactu_ordered_keys(value, orders.get(tag, [])):
                self._verifactu_render_element(element, key, value[key], orders)
        else:
            element.text = str(value)

    @api.model
    def _format_verifactu_schema_error(self, invalid):
        errors = [entry.message for entry in invalid.error_log] or [str(invalid)]
        return "\n".join(errors)

    def _validate_verifactu_registro(self, invoice_dict):
        """Return every official-XSD error in the generated registration."""
        self.ensure_one()
        if not invoice_dict:
            return None
        root_tag = next(iter(invoice_dict))
        document = etree.Element("{%s}%s" % (VERIFACTU_SCHEMA_NS, root_tag))
        values = invoice_dict[root_tag] or {}
        tree = self._get_verifactu_schema_tree()
        orders = self._get_verifactu_schema_orders(tree)
        for key in self._verifactu_ordered_keys(values, orders.get(root_tag, [])):
            self._verifactu_render_element(document, key, values[key], orders)
        try:
            etree.XMLSchema(tree).assertValid(document)
        except etree.DocumentInvalid as invalid:
            return self._format_verifactu_schema_error(invalid)
        return None
