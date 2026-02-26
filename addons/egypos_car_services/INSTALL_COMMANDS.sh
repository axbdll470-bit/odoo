#!/bin/bash
# Installation commands for EgyPOS Car Services

echo "================================================"
echo "  EgyPOS Car Services - Installation"
echo "================================================"
echo ""

# Change to Odoo directory
cd /home/ali/odoo/odoo19

echo "Choose your database name:"
read -p "Database name: " DB_NAME

if [ -z "$DB_NAME" ]; then
    echo "Error: Database name is required"
    exit 1
fi

echo ""
echo "Choose installation method:"
echo "1) Update apps list only (if Odoo is running)"
echo "2) Install module"
echo "3) Update module (if already installed)"
read -p "Enter choice (1-3): " CHOICE

case $CHOICE in
    1)
        echo ""
        echo "To update apps list in Odoo UI:"
        echo "1. Go to Apps menu"
        echo "2. Click settings icon (⋮)"
        echo "3. Click 'Update Apps List'"
        echo "4. Search for 'EgyPOS' or 'Car Services'"
        ;;
    2)
        echo ""
        echo "Installing egypos_car_services..."
        ./odoo-bin -c odoo.conf -d "$DB_NAME" -i egypos_car_services --stop-after-init
        echo ""
        echo "✓ Installation complete!"
        echo "Now start Odoo normally and look for 'Car Services' menu"
        ;;
    3)
        echo ""
        echo "Updating egypos_car_services..."
        ./odoo-bin -c odoo.conf -d "$DB_NAME" -u egypos_car_services --stop-after-init
        echo ""
        echo "✓ Update complete!"
        ;;
    *)
        echo "Invalid choice"
        exit 1
        ;;
esac

echo ""
echo "================================================"
