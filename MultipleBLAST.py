
import argparse
import subprocess
import tempfile
from pathlib import Path

import pandas as pd


BLAST_COLUMNS = [
    "query_id",
    "reference_id",
    "percent_identity",
    "alignment_length",
    "mismatches",
    "gap_opens",
    "query_start",
    "query_end",
    "reference_start",
    "reference_end",
    "evalue",
    "bit_score",
    "raw_score",
    "query_coverage_per_hsp",
]


def run_command(cmd):
    result = subprocess.run(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(
            f"Command failed:\n{' '.join(cmd)}\n\nSTDERR:\n{result.stderr}"
        )
    return result


def blast_queries_to_reference(reference_fasta, query_fasta, output_tsv=None):
    reference_fasta = Path(reference_fasta)
    query_fasta = Path(query_fasta)

    if not reference_fasta.exists():
        raise FileNotFoundError(f"Reference FASTA not found: {reference_fasta}")

    if not query_fasta.exists():
        raise FileNotFoundError(f"Query FASTA not found: {query_fasta}")

    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        blast_db = tmpdir / "reference_db"
        blast_output = tmpdir / "blast_results.tsv"

        makeblastdb_cmd = [
            "makeblastdb",
            "-in", str(reference_fasta),
            "-dbtype", "nucl",
            "-out", str(blast_db),
        ]

        outfmt = (
            "6 "
            "qseqid "
            "sseqid "
            "pident "
            "length "
            "mismatch "
            "gapopen "
            "qstart "
            "qend "
            "sstart "
            "send "
            "evalue "
            "bitscore "
            "score "
            "qcovhsp"
        )

        blastn_cmd = [
            "blastn",
            "-query", str(query_fasta),
            "-db", str(blast_db),
            "-out", str(blast_output),
            "-outfmt", outfmt,
            "-max_target_seqs", "10",
        ]

        run_command(makeblastdb_cmd)
        run_command(blastn_cmd)

        if blast_output.stat().st_size == 0:
            df = pd.DataFrame(columns=BLAST_COLUMNS)
        else:
            df = pd.read_csv(
                blast_output,
                sep="\t",
                names=BLAST_COLUMNS,
            )

            df = df.sort_values(
                by=[
                    "query_id",
                    "bit_score",
                    "percent_identity",
                    "query_coverage_per_hsp",
                    "evalue",
                ],
                ascending=[
                    True,
                    False,
                    False,
                    False,
                    True,
                ],
            )

            df = df.groupby("query_id", as_index=False).first()

        if output_tsv:
            df.to_csv(output_tsv, sep="\t", index=False)

        return df


def main():
    parser = argparse.ArgumentParser(
        description="BLAST every query DNA sequence against a reference FASTA and return the closest reference hit."
    )

    parser.add_argument(
        "-r", "--reference",
        required=True,
        help="Reference FASTA file containing reference DNA sequences.",
    )

    parser.add_argument(
        "-q", "--query",
        required=True,
        help="Query FASTA file containing DNA sequences to BLAST.",
    )

    parser.add_argument(
        "-o", "--output",
        default="closest_reference_hits.tsv",
        help="Output TSV file. Default: closest_reference_hits.tsv",
    )

    args = parser.parse_args()

    df = blast_queries_to_reference(
        reference_fasta=args.reference,
        query_fasta=args.query,
        output_tsv=args.output,
    )

    print("Done!!")


if __name__ == "__main__":
    main()