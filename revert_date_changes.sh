#!/bin/bash
# Script to revert date handling changes if they don't work

echo "Reverting date handling changes..."

# Restore from backups
cp backup_before_date_changes/Lookup3_construct.cxx src/model_topology/
cp backup_before_date_changes/SetElevation_construct.cxx src/model_topology/
cp backup_before_date_changes/SetRelease_construct.cxx src/model_topology/
cp backup_before_date_changes/SetWithdraw_construct.cxx src/model_topology/
cp backup_before_date_changes/RainEvap_construct.cxx src/model_topology/

echo "Changes reverted successfully."
