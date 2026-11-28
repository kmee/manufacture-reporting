# Copyright 2018-20 ForgeFlow S.L. (https://www.forgeflow.com)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).

import odoo.tests.common as common


class TestMRPBomCurrentStock(common.TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()

        cls.product_obj = cls.env["product.product"]
        cls.bom_obj = cls.env["mrp.bom"]
        cls.bom_line_obj = cls.env["mrp.bom.line"]

        cls.uom_unit = cls.env.ref("uom.product_uom_unit")
        cls.uom_dozen = cls.env.ref("uom.product_uom_dozen")
        cls.uom_meter = cls.env.ref("uom.product_uom_meter")
        cls.uom_kgm = cls.env.ref("uom.product_uom_kgm")
        cls.uom_gm = cls.env.ref("uom.product_uom_gram")

        cls.stock_loc = cls.env.ref("stock.stock_location_stock")

        # Create products:
        cls.product_top = cls.product_obj.create(
            {
                "name": "FP-01",
                "is_storable": True,
                "uom_id": cls.uom_dozen.id,
                "uom_po_id": cls.uom_dozen.id,
            }
        )
        cls.product_sub_1 = cls.product_obj.create(
            {
                "name": "IP-01",
                "is_storable": True,
                "uom_id": cls.uom_dozen.id,
                "uom_po_id": cls.uom_dozen.id,
            }
        )
        cls.product_sub_2 = cls.product_obj.create(
            {
                "name": "IP-02",
                "is_storable": True,
                "uom_id": cls.uom_kgm.id,
                "uom_po_id": cls.uom_kgm.id,
            }
        )
        cls.product_sub_3 = cls.product_obj.create(
            {
                "name": "IP-03",
                "is_storable": True,
                "uom_id": cls.uom_unit.id,
                "uom_po_id": cls.uom_unit.id,
            }
        )

        cls.component_1 = cls.product_obj.create(
            {
                "name": "PP-01",
                "is_storable": True,
                "uom_id": cls.uom_unit.id,
                "uom_po_id": cls.uom_unit.id,
            }
        )
        cls.component_2 = cls.product_obj.create(
            {
                "name": "PP-02",
                "is_storable": True,
                "uom_id": cls.uom_unit.id,
                "uom_po_id": cls.uom_unit.id,
            }
        )
        cls.component_3 = cls.product_obj.create(
            {
                "name": "PP-03",
                "is_storable": True,
                "uom_id": cls.uom_meter.id,
                "uom_po_id": cls.uom_meter.id,
            }
        )

        # Create Bills of Materials:
        cls.bom_top = cls.bom_obj.create(
            {
                "product_tmpl_id": cls.product_top.product_tmpl_id.id,
                "product_qty": 1.0,
                "product_uom_id": cls.uom_unit.id,
            }
        )
        cls.line_top_1 = cls.bom_line_obj.create(
            {
                "product_id": cls.product_sub_1.id,
                "bom_id": cls.bom_top.id,
                "product_qty": 1.0,
                "product_uom_id": cls.uom_dozen.id,
            }
        )
        cls.line_top_2 = cls.bom_line_obj.create(
            {
                "product_id": cls.product_sub_2.id,
                "bom_id": cls.bom_top.id,
                "product_qty": 200.0,
                "product_uom_id": cls.uom_gm.id,
            }
        )
        cls.line_top_3 = cls.bom_line_obj.create(
            {
                "product_id": cls.product_sub_3.id,
                "bom_id": cls.bom_top.id,
                "product_qty": 1.0,
                "product_uom_id": cls.uom_dozen.id,
            }
        )

        cls.bom_sub_1 = cls.bom_obj.create(
            {
                "product_tmpl_id": cls.product_sub_1.product_tmpl_id.id,
                "product_qty": 12.0,
                "product_uom_id": cls.uom_unit.id,
            }
        )
        cls.line_sub_1_1 = cls.bom_line_obj.create(
            {
                "product_id": cls.component_1.id,
                "bom_id": cls.bom_sub_1.id,
                "product_qty": 1.0,
                "product_uom_id": cls.uom_dozen.id,
            }
        )

        cls.bom_sub_2 = cls.bom_obj.create(
            {
                "product_tmpl_id": cls.product_sub_2.product_tmpl_id.id,
                "product_qty": 20.0,
                "product_uom_id": cls.uom_kgm.id,
            }
        )
        cls.line_sub_2_1 = cls.bom_line_obj.create(
            {
                "product_id": cls.component_2.id,
                "bom_id": cls.bom_sub_2.id,
                "product_qty": 1.0,
                "product_uom_id": cls.uom_unit.id,
            }
        )

        cls.bom_sub_3 = cls.bom_obj.create(
            {
                "product_tmpl_id": cls.product_sub_3.product_tmpl_id.id,
                "product_qty": 10.0,
                "product_uom_id": cls.uom_unit.id,
            }
        )
        cls.line_sub_3_1 = cls.bom_line_obj.create(
            {
                "product_id": cls.component_3.id,
                "bom_id": cls.bom_sub_3.id,
                "product_qty": 2.0,
                "product_uom_id": cls.uom_meter.id,
            }
        )

    def _product_change_qty(self, product, new_qty):
        values = {
            "product_id": product.id,
            "new_quantity": new_qty,
            "product_tmpl_id": product.product_tmpl_id.id,
        }
        wizard = self.env["stock.change.product.qty"].create(values)
        wizard.change_product_qty()

    def test_wizard(self):
        self.wizard = self.env["mrp.bom.current.stock"].create(
            {
                "product_id": self.product_top.id,
                "bom_id": self.bom_top.id,
                "location_id": self.stock_loc.id,
            }
        )
        self.wizard.do_explode()
        sol = (1, 1, 200, 0.01, 1, 2.4)
        lines = self.wizard.line_ids
        self.assertEqual(self.wizard.location_id, self.stock_loc)
        for i, line in enumerate(lines):
            self.assertEqual(line.product_qty, sol[i])
            self._product_change_qty(line.product_id, line.product_qty)
        lines._compute_qty_available_in_source_loc()
        for line in lines:
            available = line.product_id.product_tmpl_id.uom_id._compute_quantity(
                line.product_qty, line.product_uom_id
            )
            self.assertEqual(line.qty_available_in_source_loc, available)


class TestMRPBomCapacity(common.TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.stock_loc = cls.env.ref("stock.stock_location_stock")
        cls.uom_dozen = cls.env.ref("uom.product_uom_dozen")
        product_obj = cls.env["product.product"]
        cls.finished = product_obj.create({"name": "Desk", "is_storable": True})
        cls.top = product_obj.create({"name": "Top", "is_storable": True})
        cls.screw = product_obj.create({"name": "Screw", "is_storable": True})
        cls.service = product_obj.create({"name": "Assembly", "type": "service"})
        cls.bom = cls.env["mrp.bom"].create(
            {
                "product_tmpl_id": cls.finished.product_tmpl_id.id,
                "product_qty": 1.0,
                "bom_line_ids": [
                    (0, 0, {"product_id": cls.top.id, "product_qty": 1.0}),
                    (
                        0,
                        0,
                        {
                            "product_id": cls.screw.id,
                            "product_qty": 1.0,
                            "product_uom_id": cls.uom_dozen.id,
                        },
                    ),
                ],
            }
        )
        cls.env["stock.quant"]._update_available_quantity(cls.top, cls.stock_loc, 10)

    def test_capacity_and_bottleneck(self):
        # No screws in stock: the component without stock is the bottleneck.
        self.assertEqual(self.bom.bottleneck_production, 0.0)
        self.assertEqual(self.bom.bottleneck_factor, self.screw)
        # 24 screws are 2 dozens, so only 2 units can be produced.
        self.env["stock.quant"]._update_available_quantity(
            self.screw, self.stock_loc, 24
        )
        self.env.invalidate_all()
        line_top, line_screw = self.bom.bom_line_ids
        self.assertEqual(line_top.production_capacity, 10.0)
        self.assertEqual(line_screw.production_capacity, 2.0)
        self.assertEqual(self.bom.bottleneck_production, 2.0)
        self.assertEqual(self.bom.bottleneck_factor, self.screw)

    def test_non_storable_and_empty_bom(self):
        self.env["mrp.bom.line"].create(
            {"bom_id": self.bom.id, "product_id": self.service.id, "product_qty": 1}
        )
        self.assertEqual(self.bom.bottleneck_factor, self.screw)
        empty = self.env["mrp.bom"].create(
            {"product_tmpl_id": self.service.product_tmpl_id.id}
        )
        self.assertFalse(empty.bottleneck_factor)
        self.assertEqual(empty.bottleneck_production, 0.0)

    def test_line_capacity_of_non_storable_component(self):
        line = self.env["mrp.bom.line"].create(
            {"bom_id": self.bom.id, "product_id": self.service.id, "product_qty": 1}
        )
        self.assertEqual(line.production_capacity, 0.0)

    def test_line_capacity_never_negative(self):
        self.env["stock.quant"]._update_available_quantity(
            self.screw, self.stock_loc, -5
        )
        self.env.invalidate_all()
        line_screw = self.bom.bom_line_ids.filtered(
            lambda line: line.product_id == self.screw
        )
        self.assertEqual(line_screw.production_capacity, 0.0)

    def _explode(self):
        wizard = self.env["mrp.bom.current.stock"].create(
            {
                "product_id": self.finished.id,
                "bom_id": self.bom.id,
                "location_id": self.stock_loc.id,
            }
        )
        wizard.do_explode()
        return wizard

    def test_wizard_line_capacity(self):
        self.env["stock.quant"]._update_available_quantity(
            self.screw, self.stock_loc, 24
        )
        line_top, line_screw = self._explode().line_ids
        self.assertEqual(line_top.production_capacity, 10.0)
        # 24 screws are 2 dozens of the 1 dozen needed per unit
        self.assertEqual(line_screw.production_capacity, 2.0)

    def test_wizard_line_capacity_without_quantity(self):
        line = self._explode().line_ids[0]
        line.product_qty = 0.0
        self.assertEqual(line.production_capacity, 0.0)
