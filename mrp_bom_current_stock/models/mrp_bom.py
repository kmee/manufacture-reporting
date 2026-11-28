# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models


class MrpBom(models.Model):
    _inherit = "mrp.bom"

    bottleneck_factor = fields.Many2one(
        comodel_name="product.product",
        string="Bottleneck Product",
        compute="_compute_bottleneck",
        help="Component with the lowest production capacity.",
    )
    bottleneck_production = fields.Float(
        string="Production Capacity",
        compute="_compute_bottleneck",
        digits="Product Unit of Measure",
        help="Quantity of the BoM product that can be produced with the stock "
        "currently available of its components.",
    )

    @api.depends(
        "bom_line_ids.production_capacity",
        "bom_line_ids.product_id.is_storable",
    )
    def _compute_bottleneck(self):
        for bom in self:
            lines = bom.bom_line_ids.filtered(lambda line: line._has_capacity())
            limiting = fields.first(lines.sorted("production_capacity"))
            bom.bottleneck_factor = limiting.product_id
            bom.bottleneck_production = limiting.production_capacity
