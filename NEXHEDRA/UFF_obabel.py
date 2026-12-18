# ========== #
# UFF obabel #
# ========== #

import re
import subprocess

######################################################################################################################################################

def optimize_mol_with_uff(input_mol_path, output_mol_path):
    """
    Optimize a .mol file using Open Babel's UFF.
    """
    try:
        subprocess.run([
            "obabel",
            "-imol", input_mol_path,
            "-omol", "-O", output_mol_path,
            "--minimize", "--ff", "uff", "--steps", "100",
            "--noh"
        ], check=True, stderr=subprocess.DEVNULL)
        print(f"UFF optimization successful: {output_mol_path}")
    except subprocess.CalledProcessError as e:
        print("Open Babel optimization failed:", e)

######################################################################################################################################################

def energy_mol_with_uff(optimized_mol_path):
    """
    Return the UFF energy of an already optimized .mol file in kJ/mol using obenergy.
    Returns None if obenergy fails or produces no output (e.g. for very large structures).
    """
    try:
        result = subprocess.run(
            ["obenergy", "-ff", "UFF", optimized_mol_path],
            check=False,          # don't raise on non-zero exit
            text=True,
            capture_output=True,
            timeout=120           # give up after 2 minutes
        )

        m = re.search(r"TOTAL ENERGY\s*=\s*([-+]?\d*\.?\d+)", result.stdout, re.IGNORECASE)
        if not m:
            print(f"  [energy] obenergy produced no parseable output for "
                  f"{optimized_mol_path} — skipping energy calculation")
            return None

        return float(m.group(1))  # kJ/mol

    except subprocess.TimeoutExpired:
        print(f"  [energy] obenergy timed out for {optimized_mol_path} — skipping")
        return None
    except Exception as e:
        print(f"  [energy] obenergy error: {e} — skipping")
        return None