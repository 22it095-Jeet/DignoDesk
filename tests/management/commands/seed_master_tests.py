from django.core.management.base import BaseCommand

from tests.models import MasterTest


SEED_TESTS = [
    {"name": "Complete Blood Count", "short_name": "CBC", "category": "Hematology", "description": "Measures RBC, WBC, platelets, hemoglobin, hematocrit."},
    {"name": "Lipid Profile", "short_name": "LIPID", "category": "Biochemistry", "description": "Cholesterol, HDL, LDL, triglycerides."},
    {"name": "Thyroid Stimulating Hormone", "short_name": "TSH", "category": "Endocrinology", "description": "Assesses thyroid function."},
    {"name": "Glycated Hemoglobin", "short_name": "HbA1c", "category": "Diabetes", "description": "Average blood glucose over 2-3 months."},
    {"name": "Vitamin D (25-OH)", "short_name": "VITD", "category": "Vitamins", "description": "25-hydroxy vitamin D levels."},
    {"name": "Liver Function Test", "short_name": "LFT", "category": "Biochemistry", "description": "AST, ALT, ALP, bilirubin, albumin."},
    {"name": "Renal Function Test", "short_name": "RFT", "category": "Biochemistry", "description": "Urea, creatinine, electrolytes."},
    {"name": "C-Reactive Protein", "short_name": "CRP", "category": "Immunology", "description": "Inflammation marker."},
    {"name": "Prothrombin Time/INR", "short_name": "PT-INR", "category": "Coagulation", "description": "Clotting time and INR."},
    {"name": "Urine Routine & Microscopy", "short_name": "URM", "category": "Urinalysis", "description": "Physical, chemical, microscopic exam."},
    {"name": "Serum Calcium", "short_name": "CALCIUM", "category": "Biochemistry", "description": "Serum calcium levels."},
]


class Command(BaseCommand):
    help = "Populates MasterTest with common laboratory tests"

    def handle(self, *args, **options):
        created_count = 0
        for item in SEED_TESTS:
            obj, created = MasterTest.objects.get_or_create(
                short_name=item["short_name"],
                defaults={
                    "name": item["name"],
                    "category": item["category"],
                    "description": item.get("description", ""),
                },
            )
            if created:
                created_count += 1
        self.stdout.write(self.style.SUCCESS(f"Seeded {created_count} new MasterTest records."))


