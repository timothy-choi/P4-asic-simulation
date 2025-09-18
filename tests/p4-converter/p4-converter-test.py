import subprocess
import os
import filecmp
import pytest
import shutil

# Permanent folder for generated files
GENERATED_DIR = os.path.abspath("tests/generated")
os.makedirs(GENERATED_DIR, exist_ok=True)

# Helper to get absolute paths
def abs_path(path):
    return os.path.abspath(path)

# Test cases: ingress, egress, golden output
test_cases = [
    (abs_path("tests/p4-converter/inputs/ingress_test1.rtl"),
     abs_path("tests/p4-converter/inputs/egress_test1.rtl"),
     abs_path("tests/p4-converter/outputs/test1_output.p4")),

    (abs_path("tests/p4-converter/inputs/ingress_test2.rtl"),
     abs_path("tests/p4-converter/inputs/egress_test2.rtl"),
     abs_path("tests/p4-converter/outputs/test2_output.p4")),

    (abs_path("tests/p4-converter/inputs/ingress_test3.rtl"),
     abs_path("tests/p4-converter/inputs/egress_test3.rtl"),
     abs_path("tests/p4-converter/outputs/test3_output.p4")),
]

def run_converter(ingress_file, egress_file, output_file):
    """Run the p4-converter.py script."""
    result = subprocess.run(
        ["python3", "p4-converter.py", ingress_file, egress_file, output_file],
        capture_output=True,
        text=True
    )
    print("STDOUT:", result.stdout)
    print("STDERR:", result.stderr)
    return result

@pytest.mark.parametrize("ingress,egress,golden", test_cases)
def test_converter_golden(ingress, egress, golden, tmp_path):
    output_file = tmp_path / "out.p4"

    result = run_converter(ingress, egress, str(output_file))

    if os.path.getsize(golden) > 0:
        assert result.returncode == 0, f"Converter failed: {result.stderr}"
        assert output_file.exists(), "Expected output file but none was generated"
        assert output_file.stat().st_size > 0, "Output file should not be empty"
    else:
        assert result.returncode != 0 or not output_file.exists() or output_file.stat().st_size == 0, \
            "Expected converter to fail or generate an empty file for empty golden"

    if os.path.getsize(golden) > 0:
        test_name = os.path.splitext(os.path.basename(golden))[0]
        permanent_file = os.path.join(GENERATED_DIR, f"{test_name}_generated.p4")
        shutil.copy(output_file, permanent_file)
        print(f"Generated file saved to: {permanent_file}")

        assert filecmp.cmp(output_file, golden), f"Generated P4 does not match {golden}"
