import argparse
import subprocess
import sys
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent

DEFAULT_DB_ORF1 = BASE_DIR / "databases" / "2024.02.09_REF-Genomes_NoV-only2_ORF1-nt.fasta"
DEFAULT_DB_ORF2 = BASE_DIR / "databases" / "2024.02.09_REF-Genomes_NoV-only2_ORF2-ORF3-nt.fasta"
DEFAULT_METADATA = BASE_DIR / "databases" / "2024.02.09_typingResults_NoV-only.xlsx"

DEFAULT_SCRIPT1 = BASE_DIR / "MultipleBLAST.py"
DEFAULT_SCRIPT2 = BASE_DIR / "ORF1_in_table.py"
DEFAULT_SCRIPT3 = BASE_DIR / "ORF2_in_table.py"
DEFAULT_SCRIPT4 = BASE_DIR / "MergeTables.py"


def run_command(cmd):
    print("\nRunning:")
    print(" ".join(map(str, cmd)))

    result = subprocess.run(cmd, text=True)

    if result.returncode != 0:
        raise RuntimeError(f"Command failed: {' '.join(map(str, cmd))}")


def main():
    parser = argparse.ArgumentParser(
        description="Run ORF1 and ORF2 BLAST/genotyping pipeline and merge outputs."
    )

    parser.add_argument(
        "--query",
        required=True,
        help="Input query FASTA file with multiple sequences."
    )

    parser.add_argument(
        "--db_orf1",
        default=str(DEFAULT_DB_ORF1),
        help="ORF1 reference FASTA database."
    )

    parser.add_argument(
        "--db_orf2",
        default=str(DEFAULT_DB_ORF2),
        help="ORF2 reference FASTA database."
    )

    parser.add_argument(
        "--metadata",
        default=str(DEFAULT_METADATA),
        help="Metadata Excel file."
    )

    parser.add_argument(
        "--script1",
        default=str(DEFAULT_SCRIPT1),
        help="Script for BLAST against reference FASTA."
    )

    parser.add_argument(
        "--script2",
        default=str(DEFAULT_SCRIPT2),
        help="Script for adding ORF1 polymerase type."
    )

    parser.add_argument(
        "--script3",
        default=str(DEFAULT_SCRIPT3),
        help="Script for adding ORF2 capsid type."
    )

    parser.add_argument(
        "--script4",
        default=str(DEFAULT_SCRIPT4),
        help="Script for merging ORF1 and ORF2 tables."
    )

    parser.add_argument(
        "--output",
        default="final_ORF1_ORF2_table.tsv",
        help="Final merged output table."
    )

    args = parser.parse_args()

    query = Path(args.query).resolve()
    db_orf1 = Path(args.db_orf1).resolve()
    db_orf2 = Path(args.db_orf2).resolve()
    metadata = Path(args.metadata).resolve()

    script1 = Path(args.script1).resolve()
    script2 = Path(args.script2).resolve()
    script3 = Path(args.script3).resolve()
    script4 = Path(args.script4).resolve()

    output = Path(args.output).resolve()

    required_files = [
        query,
        db_orf1,
        db_orf2,
        metadata,
        script1,
        script2,
        script3,
        script4,
    ]

    for file in required_files:
        if not file.exists():
            raise FileNotFoundError(f"Required file not found: {file}")

    orf1_blast = output.parent / "closest_refs_ORF1.tsv"
    orf1_genotype = output.parent / "closest_refs_ORF1_Genotype.tsv"

    orf2_blast = output.parent / "closest_refs_ORF2.tsv"
    orf2_genotype = output.parent / "closest_refs_ORF2_Genotype.tsv"

    intermediate_files = [
        orf1_blast,
        orf1_genotype,
        orf2_blast,
        orf2_genotype,
    ]

    pipeline_success = False

    try:
        run_command([
            sys.executable, script1,
            "--reference", db_orf1,
            "--query", query,
            "--output", orf1_blast,
        ])

        run_command([
            sys.executable, script2,
            "--table1", orf1_blast,
            "--table2", metadata,
            "--output", orf1_genotype,
        ])

        run_command([
            sys.executable, script1,
            "--reference", db_orf2,
            "--query", query,
            "--output", orf2_blast,
        ])

        run_command([
            sys.executable, script3,
            "--table1", orf2_blast,
            "--table2", metadata,
            "--output", orf2_genotype,
        ])

        run_command([
            sys.executable, script4,
            "--table1", orf1_genotype,
            "--table2", orf2_genotype,
            "--output", output,
        ])

        pipeline_success = True

        print("\nPipeline finished successfully.")
        print(f"Final output: {output}")

    finally:
        if pipeline_success:
            print("\nCleaning intermediate files...")

            for file in intermediate_files:
                try:
                    if file.exists():
                        file.unlink()
                        print(f"Deleted: {file}")
                except Exception as e:
                    print(f"Warning: could not delete {file}: {e}")

        else:
            print(
                "\nPipeline did not finish successfully. "
                "Intermediate files have been preserved for debugging."
            )


if __name__ == "__main__":
    main()