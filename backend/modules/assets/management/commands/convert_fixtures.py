"""
Management command to convert fixtures from old app labels to new app labels.

This is a template command that can be used if fixtures need to be converted
from the old structure (e.g., 'stocks' app) to the new structure ('assets' app).

Usage:
    python manage.py convert_fixtures <input_file> <output_file>

Note: This is a minimal template. Actual conversion logic should be added
based on specific requirements.
"""

from django.core.management.base import BaseCommand
import json
import sys


class Command(BaseCommand):
    help = 'Convert fixtures from old app labels to new app labels'

    def add_arguments(self, parser):
        parser.add_argument('input_file', type=str, help='Input fixture file path')
        parser.add_argument('output_file', type=str, help='Output fixture file path')
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be changed without writing the file',
        )

    def handle(self, *args, **options):
        input_file = options['input_file']
        output_file = options['output_file']
        dry_run = options['dry_run']

        try:
            with open(input_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except FileNotFoundError:
            self.stdout.write(self.style.ERROR(f'File not found: {input_file}'))
            sys.exit(1)
        except json.JSONDecodeError as e:
            self.stdout.write(self.style.ERROR(f'Invalid JSON: {e}'))
            sys.exit(1)

        # Conversion mapping
        # 예: 'stocks' → 'assets', 'youtube' → 'media'
        conversions = {
            'stocks.': 'assets.',
            'youtube.': 'media.',
        }

        changes = []
        for item in data:
            old_model = item.get('model', '')
            if old_model:
                for old_prefix, new_prefix in conversions.items():
                    if old_model.startswith(old_prefix):
                        new_model = old_model.replace(old_prefix, new_prefix, 1)
                        if dry_run:
                            changes.append(f"  {old_model} → {new_model}")
                        else:
                            item['model'] = new_model

        if dry_run:
            if changes:
                self.stdout.write(self.style.WARNING('Changes that would be made:'))
                for change in changes:
                    self.stdout.write(change)
            else:
                self.stdout.write(self.style.SUCCESS('No changes needed'))
        else:
            try:
                with open(output_file, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=2, ensure_ascii=False)
                self.stdout.write(
                    self.style.SUCCESS(f'Successfully converted: {input_file} → {output_file}')
                )
                if changes:
                    self.stdout.write(f'Made {len(changes)} model conversions')
            except IOError as e:
                self.stdout.write(self.style.ERROR(f'Error writing file: {e}'))
                sys.exit(1)

