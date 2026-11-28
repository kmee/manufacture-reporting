# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models


class MrpBomLine(models.Model):
    _inherit = "mrp.bom.line"

    production_capacity = fields.Float(
        compute="_compute_production_capacity",
        digits="Product Unit of Measure",
        help="Quantity of the BoM product that can be produced with the stock "
        "currently available of this component, in the unit of measure of the BoM.",
    )

    @api.depends(
        "product_id.free_qty",
        "product_id.is_storable",
        "product_qty",
        "product_uom_id",
        "bom_id.product_qty",
    )
    def _compute_production_capacity(self):
        for line in self:
            if not line._has_capacity():
                line.production_capacity = 0.0
                continue
            available = line.product_id.uom_id._compute_quantity(
                max(line.product_id.free_qty, 0.0), line.product_uom_id
            )
            line.production_capacity = (
                available / line.product_qty * line.bom_id.product_qty
            )

    def _has_capacity(self):
        """Only storable components with a quantity limit the production."""
        self.ensure_one()
        return self.product_id.is_storable and self.product_qty > 0
