# -*- coding: utf-8 -*-
# Part of EgyPOS. See LICENSE file for full copyright and licensing details.


def _column_exists(cr, table, column):
    """Check if a legacy column is still present in the database."""
    cr.execute(
        """
        SELECT 1
          FROM information_schema.columns
         WHERE table_schema = current_schema()
           AND table_name = %s
           AND column_name = %s
        LIMIT 1
        """,
        (table, column),
    )
    return bool(cr.fetchone())


def _migrate_selection_to_many2one(env, table, legacy_column, target_column, model_name):
    """Copy legacy selection values into the new Many2one column using the record code."""
    if not _column_exists(env.cr, table, legacy_column):
        return

    env.cr.execute(
        f"SELECT id, {legacy_column} FROM {table} "
        f"WHERE {legacy_column} IS NOT NULL AND {legacy_column} != ''"
    )
    rows = env.cr.fetchall()
    if not rows:
        return

    code_index = {
        rec.code: rec.id
        for rec in env[model_name].with_context(active_test=False).search([])
        if rec.code
    }

    updates = [
        (code_index.get(code), record_id)
        for record_id, code in rows
        if code_index.get(code)
    ]
    if not updates:
        return

    env.cr.executemany(
        f"UPDATE {table} SET {target_column} = %s WHERE id = %s",
        updates,
    )


def post_init_hook(env):
    _migrate_selection_to_many2one(
        env,
        table='workshop_vehicle',
        legacy_column='fuel_type',
        target_column='fuel_type_id',
        model_name='workshop.vehicle.fuel.type',
    )
    _migrate_selection_to_many2one(
        env,
        table='workshop_vehicle',
        legacy_column='transmission_type',
        target_column='transmission_type_id',
        model_name='workshop.vehicle.transmission',
    )
