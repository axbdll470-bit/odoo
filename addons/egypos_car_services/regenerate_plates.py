#!/usr/bin/env python3
"""
Script to regenerate all license plate images
Run this from the Odoo shell:
./odoo-bin shell -c odoo.conf -d your_database
Then run:
exec(open('/home/ali/odoo/odoo19/samx/egypos_car_services/regenerate_plates.py').read())
"""

# Get all vehicles
vehicles = env['workshop.vehicle'].search([])
print(f"Found {len(vehicles)} vehicles")

# Force recompute plate images
for vehicle in vehicles:
    try:
        vehicle._compute_plate_image()
        print(f"✓ Regenerated plate for {vehicle.plate_number}")
    except Exception as e:
        print(f"✗ Failed for {vehicle.plate_number}: {e}")

# Commit the changes
env.cr.commit()
print(f"\nDone! Regenerated {len(vehicles)} license plates with Saudi emblem")